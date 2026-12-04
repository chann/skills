"""Package contract for prune-instructions, and its script against real Git repositories."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "skill-forge"
SKILL = PACKAGE / "skills" / "prune-instructions"
SCRIPT = SKILL / "scripts" / "prune_instructions.py"
COMMAND = PACKAGE / "commands" / "prune-instructions.md"


def script(*args, cwd):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)


def git(cwd, *args):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def write(root, files):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")


PROSE = {
    "AGENTS.md": ("root", "Run the tests before you finish.\nUse tabs.\n"),
    "README.md": ("doc", "# Demo\n"),
    "docs/arch.md": ("doc", "The app has one module.\n"),
    ".cursor/rules/style.mdc": ("rule", "Prefer small functions.\n"),
    "commands/go.md": ("command", "Run the app.\n"),
    "skills/demo/SKILL.md": ("skill", "---\nname: demo\n---\nDo the demo.\n"),
    "skills/demo/references/guide.md": ("skill", "A longer guide.\n"),
}
KINDS = {path: kind for path, (kind, _) in PROSE.items()}
PROSE = {path: text for path, (_, text) in PROSE.items()}
CODE = {
    "skills/demo/scripts/tool.py": "print('tool')\n",
    "src/app.py": "def answer():\n    return 41\n",
}


class PruneInstructionsPackageTests(unittest.TestCase):
    def test_package_files_exist(self):
        for path in (COMMAND, SKILL / "SKILL.md", SKILL / "agents" / "openai.yaml",
                     SKILL / "evals" / "evals.json", SCRIPT):
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())

    def test_frontmatter_names_selectors_and_siblings(self):
        front = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[1]
        self.assertIn("name: prune-instructions\n", front)
        self.assertIn("description: Use when", front)
        self.assertNotIn("disable-model-invocation", front)
        for token in ("/prune-instructions", "$prune-instructions", ".instruction-audits/",
                      "reflect", "skill-audit", "no-comments"):
            with self.subTest(token=token):
                self.assertIn(token, front)
        self.assertIn("$prune-instructions", (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8"))
        self.assertIn("Use the **prune-instructions** skill", COMMAND.read_text(encoding="utf-8"))

    def test_steps_run_in_order(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        steps = [text.find(heading) for heading in (
            "## 1. Inventory and classify", "## 2. Enforce, then delete",
            "## 3. Pre-register the ablation", "## 4. Run, audit, blind, grade",
            "## 5. Apply the verdict",
        )]
        self.assertNotIn(-1, steps)
        self.assertEqual(steps, sorted(steps))

    def test_every_documented_subcommand_exists(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        used = set(re.findall(r'python3 "\$S" (\w+)', text))
        self.assertEqual({"inventory", "stage", "blind", "verdict"}, used)
        for name in used:
            with self.subTest(subcommand=name):
                self.assertEqual(0, script(name, "--help", cwd=ROOT).returncode)

    def test_evals_meet_the_contract(self):
        payload = json.loads((SKILL / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual("prune-instructions", payload["skill_name"])
        self.assertGreaterEqual(len(payload["evals"]), 3)
        for entry in payload["evals"]:
            self.assertGreaterEqual(len(entry["assertions"]), 2)


class PruneInstructionsScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name).resolve()
        cls.repo = cls.root / "repo"
        cls.repo.mkdir()
        git(cls.repo, "init", "-q", "-b", "main")
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid"),
                           ("commit.gpgsign", "false")):
            git(cls.repo, "config", key, value)
        write(cls.repo, {**PROSE, **CODE})
        git(cls.repo, "add", "-A")
        git(cls.repo, "commit", "-qm", "everything")
        cls.everything = git(cls.repo, "rev-parse", "HEAD")

        git(cls.repo, "rm", "-rq", "docs", ".cursor", "commands", "skills")
        write(cls.repo, {"AGENTS.md": "Run the tests before you finish.\n"})
        git(cls.repo, "commit", "-qam", "root only")
        cls.lean = git(cls.repo, "rev-parse", "HEAD")

        write(cls.repo, {"src/app.py": "def answer():\n    return 42\n"})
        git(cls.repo, "commit", "-qam", "also change the code")
        cls.code_too = git(cls.repo, "rev-parse", "HEAD")
        git(cls.repo, "checkout", "-q", cls.everything)

        cls.staged = cls.root / "eval"
        cls.stage = script(
            "stage", "--arm", f"big={cls.everything}", "--arm", f"small={cls.lean}",
            "--task", "t1", "--replicates", "2", "--margin", "2", "--dir", str(cls.staged), cwd=cls.repo,
        )
        cls.key = json.loads((cls.staged / "key.json").read_text(encoding="utf-8"))

    def runs_of(self, arm):
        return [run for run, entry in self.key["runs"].items() if entry["arm"] == arm]

    def scores(self, big, small):
        path = self.root / f"scores-{big}-{small}.json"
        points = {run: big if entry["arm"] == "big" else small for run, entry in self.key["runs"].items()}
        path.write_text(json.dumps(points), encoding="utf-8")
        return path

    def test_inventory_lists_prose_with_kind_and_bytes(self):
        lines = script("inventory", cwd=self.repo).stdout.splitlines()
        rows = {parts[2]: (int(parts[0]), parts[1]) for parts in (line.split() for line in lines[:-1])}
        sizes = {path: len(text.encode("utf-8")) for path, text in PROSE.items()}
        self.assertEqual({path: (sizes[path], KINDS[path]) for path in PROSE}, rows)
        self.assertIn(f"{sum(sizes.values())}  total in {len(PROSE)} files", lines[-1])

    def test_stage_refuses_arms_that_differ_in_code(self):
        result = script(
            "stage", "--arm", f"big={self.everything}", "--arm", f"small={self.code_too}",
            "--task", "t1", "--margin", "2", "--dir", str(self.root / "bad-arms"), cwd=self.repo,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn("src/app.py", result.stderr)
        self.assertNotIn("skills/demo/scripts/tool.py", result.stderr)
        self.assertFalse((self.root / "bad-arms").exists())

    def test_stage_refuses_a_directory_that_loads_instructions(self):
        write(self.root, {"loaded/CLAUDE.md": "A parent's instructions.\n"})
        for target, reason in ((self.repo / "eval", "inside the repository"),
                               (self.root / "loaded" / "eval", "CLAUDE.md would load into every run")):
            with self.subTest(target=target.relative_to(self.root)):
                result = script(
                    "stage", "--arm", f"big={self.everything}", "--arm", f"small={self.lean}",
                    "--task", "t1", "--margin", "2", "--dir", str(target), cwd=self.repo,
                )
                self.assertNotEqual(0, result.returncode)
                self.assertIn(reason, result.stderr)
                self.assertFalse(target.exists())

    def test_stage_refuses_identical_arms(self):
        result = script(
            "stage", "--arm", f"big={self.everything}", "--arm", f"same={self.everything}",
            "--task", "t1", "--margin", "2", "--dir", str(self.root / "twins"), cwd=self.repo,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn("arms big and same are identical", result.stderr)

    def test_stage_writes_one_isolated_checkout_per_run(self):
        self.assertEqual(0, self.stage.returncode, self.stage.stderr)
        self.assertEqual(2, self.key["margin"])
        self.assertEqual(2, len(self.runs_of("big")))
        self.assertEqual(2, len(self.runs_of("small")))
        self.assertGreater(self.key["arms"]["big"]["bytes"], self.key["arms"]["small"]["bytes"])
        self.assertEqual(sorted(self.key["runs"]), sorted(p.name for p in (self.staged / "runs").iterdir()))
        for run, entry in self.key["runs"].items():
            folder = self.staged / "runs" / run
            with self.subTest(run=run):
                self.assertNotIn(entry["arm"], run)
                self.assertEqual("1", git(folder, "rev-list", "--count", entry["base"]))
                self.assertNotIn(entry["base"], (self.everything, self.lean))
                self.assertEqual(entry["arm"] == "big", (folder / "skills/demo/SKILL.md").exists())
                self.assertTrue((folder / "src/app.py").exists())

    def test_blind_keeps_the_work_and_drops_hashes_and_arm_text(self):
        run = self.runs_of("big")[0]
        folder = self.staged / "runs" / run
        write(folder, {"src/app.py": "def answer():\n    return 42\n"})
        git(folder, "-c", "user.name=c", "-c", "user.email=c@example.invalid", "commit", "-qam", "big arm fix")
        write(folder, {"src/new.py": "NEW = True\n", "AGENTS.md": "Rewritten by the candidate.\n"})

        result = script("blind", "--dir", str(self.staged), cwd=self.root)
        self.assertEqual(0, result.returncode, result.stderr)
        patch = (self.staged / "blinded" / f"{run}.patch").read_text(encoding="utf-8")
        self.assertIn("+    return 42", patch)
        self.assertIn("+NEW = True", patch)
        self.assertNotIn("AGENTS.md", patch)
        self.assertNotIn("big arm fix", patch)
        self.assertNotRegex(patch, r"(?m)^index ")
        untouched = self.runs_of("small")[0]
        self.assertEqual("", (self.staged / "blinded" / f"{untouched}.patch").read_text(encoding="utf-8"))

    def test_verdict_drops_the_larger_arm_inside_the_margin(self):
        result = script("verdict", "--dir", str(self.staged), "--scores", str(self.scores(11, 10)), cwd=self.root)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("drop big: +1 over small misses the margin of 2", result.stdout)
        self.assertIn(f"verdict: keep small; apply with git merge --ff-only {self.lean}", result.stdout)

    def test_verdict_keeps_the_larger_arm_that_meets_the_margin(self):
        result = script("verdict", "--dir", str(self.staged), "--scores", str(self.scores(12, 10)), cwd=self.root)
        self.assertIn("keep big: +2 over small meets the margin of 2", result.stdout)
        self.assertIn(f"verdict: keep big; apply with git merge --ff-only {self.everything}", result.stdout)

    def test_verdict_needs_a_number_for_every_run(self):
        path = self.scores(12, 10)
        points = json.loads(path.read_text(encoding="utf-8"))
        ungraded = sorted(points)[0]
        points[ungraded] = None
        path.write_text(json.dumps(points), encoding="utf-8")
        result = script("verdict", "--dir", str(self.staged), "--scores", str(path), cwd=self.root)
        self.assertNotEqual(0, result.returncode)
        self.assertIn(f"no numeric score for: {ungraded}", result.stderr)


if __name__ == "__main__":
    unittest.main()
