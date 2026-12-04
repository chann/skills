#!/usr/bin/env python3
"""Inventory agent-facing text and stage a blinded ablation of it.

Run inside the repository under audit:

  inventory                     list every instruction, rule, skill, command, and doc file
  stage --arm NAME=COMMIT ...   check the arms, then write one isolated checkout per run
  blind --dir DIR               write one label-free patch per run for the judge
  verdict --dir DIR --scores F  unblind the scores and apply the registered prune rule
"""
from __future__ import annotations

import argparse
import json
import secrets
import statistics
import subprocess
import sys
import tarfile
from pathlib import Path, PurePosixPath

ROOT_FILES = {
    "AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md",
    ".cursorrules", ".windsurfrules", ".clinerules", ".goosehints", "copilot-instructions.md",
}
RULE_DIRS = (
    "/.cursor/rules/", "/.claude/rules/", "/.windsurf/rules/", "/.roo/rules/",
    "/.clinerules/", "/.kiro/steering/", "/.github/instructions/",
)
PROSE_SUFFIXES = {".md", ".mdc"}
COMMAND_DIRS = {"commands", "prompts", "agents"}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace"
    )
    if result.returncode:
        sys.exit(f"git {' '.join(args)} failed in {cwd}: {result.stderr.strip()}")
    return result.stdout


def skill_dirs(paths) -> set[str]:
    found = {str(PurePosixPath(p).parent) for p in paths if PurePosixPath(p).name == "SKILL.md"}
    return found - {"."}


def in_skill(path: str, skills: set[str]) -> bool:
    return any(str(parent) in skills for parent in PurePosixPath(path).parents)


def kind(path: str, skills: set[str]) -> str | None:
    """The kind of agent-facing prose at `path`, or None for anything else."""
    p = PurePosixPath(path)
    if p.name in ROOT_FILES:
        return "root"
    if any(folder in f"/{path}" for folder in RULE_DIRS):
        return "rule"
    if p.suffix.lower() not in PROSE_SUFFIXES:
        return None
    if p.name == "SKILL.md" or in_skill(path, skills):
        return "skill"
    if p.parent.name in COMMAND_DIRS:
        return "command"
    return "doc"


def inventory(_args: argparse.Namespace) -> None:
    repo = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
    listed = git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
    # A symlink is skipped: its target is listed on its own.
    paths = [p for p in listed if p and (repo / p).is_file() and not (repo / p).is_symlink()]
    skills = skill_dirs(paths)
    rows = [((repo / p).stat().st_size, kind(p, skills), p) for p in paths if kind(p, skills)]
    totals: dict[str, int] = {}
    for size, label, path in sorted(rows, key=lambda row: (-row[0], row[2])):
        totals[label] = totals.get(label, 0) + size
        print(f"{size:>9}  {label:<8} {path}")
    by_kind = ", ".join(f"{label} {size}" for label, size in sorted(totals.items()))
    print(f"{sum(totals.values()):>9}  total in {len(rows)} files ({by_kind})")


def tree(repo: Path, commit: str) -> dict[str, tuple[str, int]]:
    """Every file in `commit` as path -> (blob id, bytes)."""
    files = {}
    for entry in git(repo, "ls-tree", "-r", "-l", "-z", commit).split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            _mode, _type, blob, size = meta.split()
            files[path] = (blob, int(size) if size.isdigit() else 0)
    return files


def export(repo: Path, commit: str, dest: Path) -> str:
    """Write `commit` to `dest` as a new repository with one commit and no trace of its origin."""
    dest.mkdir(parents=True)
    # shortcut: git archive leaves out export-ignore paths and submodule contents,
    # export another way when a task needs them.
    archive = subprocess.Popen(["git", "archive", commit], cwd=repo, stdout=subprocess.PIPE)
    with tarfile.open(fileobj=archive.stdout, mode="r|") as tar:
        tar.extractall(dest, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
    if archive.wait():
        sys.exit(f"git archive {commit} failed")
    git(dest, "init", "-q")
    git(dest, "add", "-A")
    git(
        dest, "-c", "user.name=base", "-c", "user.email=base@localhost",
        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
        "commit", "-q", "-m", "base",
    )
    return git(dest, "rev-parse", "HEAD").strip()


def stage(args: argparse.Namespace) -> None:
    repo = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip()).resolve()
    out = Path(args.dir).resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty")
    for folder in (out, *out.parents):
        if folder == repo:
            sys.exit(f"{out} is inside the repository, so every run would load its instructions")
        loaded = sorted(name for name in ROOT_FILES if (folder / name).exists())
        if loaded:
            sys.exit(f"{folder / loaded[0]} would load into every run; stage somewhere else")

    arms: dict[str, str] = {}
    for spec in args.arm:
        name, _, rev = spec.partition("=")
        if not name or not rev or name in arms:
            sys.exit(f"--arm takes NAME=COMMIT with a unique name, got {spec!r}")
        arms[name] = git(repo, "rev-parse", "--verify", f"{rev}^{{commit}}").strip()
    if len(arms) < 2:
        sys.exit("an ablation needs at least two arms")

    trees = {name: tree(repo, commit) for name, commit in arms.items()}
    skills = skill_dirs(path for files in trees.values() for path in files)
    differing = sorted(
        path for path in set().union(*trees.values())
        if len({files.get(path) for files in trees.values()}) > 1
    )
    outside = [p for p in differing if not kind(p, skills) and not in_skill(p, skills)]
    if outside:
        sys.exit("arms may differ only in agent-facing text, but also differ in:\n  " + "\n  ".join(outside))
    seen: dict[frozenset, str] = {}
    for name, files in trees.items():
        twin = seen.setdefault(frozenset(files.items()), name)
        if twin != name:
            sys.exit(f"arms {twin} and {name} are identical; drop one")

    key = {"margin": args.margin, "arms": {}, "under_test": differing, "runs": {}}
    for name, commit in arms.items():
        size = sum(size for path, (_, size) in trees[name].items() if kind(path, skills))
        key["arms"][name] = {"commit": commit, "bytes": size}
        print(f"{size:>9}  {name}")
        for task in args.task:
            for _ in range(args.replicates):
                run = secrets.token_hex(4)
                base = export(repo, commit, out / "runs" / run)
                key["runs"][run] = {"arm": name, "task": task, "base": base}
    (out / "key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    for run, entry in sorted(key["runs"].items()):
        print(f"{out / 'runs' / run}  {entry['task']}")


def blind(args: argparse.Namespace) -> None:
    out = Path(args.dir).resolve()
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    (out / "blinded").mkdir(exist_ok=True)
    hidden = [f":(exclude,literal){path}" for path in key["under_test"]]
    for run, entry in sorted(key["runs"].items()):
        folder = out / "runs" / run
        git(folder, "add", "-A")
        patch = git(folder, "diff", "--cached", "--no-color", "--no-ext-diff", entry["base"], "--", ".", *hidden)
        lines = [line for line in patch.splitlines(keepends=True) if not line.startswith("index ")]
        target = out / "blinded" / f"{run}.patch"
        target.write_text("".join(lines), encoding="utf-8")
        print(f"{target}  {entry['task']}")


def verdict(args: argparse.Namespace) -> None:
    key = json.loads((Path(args.dir) / "key.json").read_text(encoding="utf-8"))
    scores = json.loads(Path(args.scores).read_text(encoding="utf-8"))
    missing = sorted(run for run in key["runs"] if not isinstance(scores.get(run), (int, float)))
    if missing:
        sys.exit("no numeric score for: " + ", ".join(missing))

    runs: dict[str, dict[str, list[float]]] = {}
    for run, entry in key["runs"].items():
        runs.setdefault(entry["arm"], {}).setdefault(entry["task"], []).append(scores[run])
    order = sorted(key["arms"], key=lambda arm: key["arms"][arm]["bytes"])
    score = {}
    for arm in order:
        medians = {task: statistics.median(points) for task, points in sorted(runs[arm].items())}
        score[arm] = statistics.mean(medians.values())
        per_task = "  ".join(f"{task}={median:g}" for task, median in medians.items())
        print(f"{key['arms'][arm]['bytes']:>9}  {arm}  {per_task}  score={score[arm]:g}")

    keep, margin = order[0], key["margin"]
    for arm in order[1:]:
        gain = score[arm] - score[keep]
        if gain >= margin:
            print(f"keep {arm}: {gain:+g} over {keep} meets the margin of {margin:g}")
            keep = arm
        else:
            print(f"drop {arm}: {gain:+g} over {keep} misses the margin of {margin:g}")
    print(f"verdict: keep {keep}; apply with git merge --ff-only {key['arms'][keep]['commit']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inventory").set_defaults(run=inventory)
    staging = commands.add_parser("stage")
    staging.add_argument("--arm", action="append", required=True, metavar="NAME=COMMIT")
    staging.add_argument("--task", action="append", required=True, metavar="ID")
    staging.add_argument("--replicates", type=int, default=3)
    staging.add_argument("--margin", type=float, required=True)
    staging.add_argument("--dir", required=True)
    staging.set_defaults(run=stage)
    blinding = commands.add_parser("blind")
    blinding.add_argument("--dir", required=True)
    blinding.set_defaults(run=blind)
    judging = commands.add_parser("verdict")
    judging.add_argument("--dir", required=True)
    judging.add_argument("--scores", required=True)
    judging.set_defaults(run=verdict)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
