---
name: prune-instructions
description: Use when the user wants a repository's agent-facing text cut down to what earns its context, including "AGENTS.md 다이어트 해줘", "에이전트 지침 줄여줘", "스킬이랑 문서 중에 실제로 도움 되는 것만 남겨줘", "prune our agent instructions", "which docs and skills earn their context window", "replace these rules with lints and tests", "ablate our skills", "/prune-instructions", or "$prune-instructions". Inventories every instruction, rule, skill, command, and doc file by byte size, moves each enforceable claim into a lint, type, or test before deleting its prose, then stages a blinded ablation whose prune rule is fixed before the first run and deletes what fails it, leaving a scorecard under `.instruction-audits/`. To turn a new lesson into enforcement use reflect, to check packages against the skill contract use skill-audit, and for comments inside code use no-comments.
---

# Prune Instructions

Agent-facing text spends context in every session that loads it, and nothing
tests whether it helps. Move what a machine can check into a check, delete what
the code already says, and keep the rest only when a blinded ablation shows
agents do measurably better with it.

`scripts/prune_instructions.py` sits beside this file; `$S` below is its path.
The record is `.instruction-audits/<YYYY-MM-DD>-<slug>.md`. Create it at step 1
and fill it as each step finishes. Work on a local branch and never push.

## 1. Inventory and classify

Run `python3 "$S" inventory` in the repository. It lists every instruction,
rule, skill, command, and doc file with its byte size and kind; `root` marks
the files a host loads on its own. In the record, list each file's claims and give every
claim one class:

- **restates** — the code, the types, or a config file already says it.
- **enforceable** — a lint, a compiler check, a typed API, a test, or a CI step
  could reject a violation.
- **judgment** — nothing mechanical can check it.

Gate: every listed file has its claims classified, or is marked out of scope
with a reason (a changelog, a test fixture, a page written for end users).

## 2. Enforce, then delete

- **restates** — delete the prose.
- **enforceable** — build the check where the project already runs checks: its
  linter, type checker, test suite, or CI. Break the rule on purpose and watch
  the check fail with a message that names the fix, then delete the prose in
  the same commit. A claim whose check cannot be made to fail is **judgment**.
- **judgment** — cut it to its shortest form and leave it for the ablation.

Shrink the root instruction files to what no check catches. Gate: the project's
own checks pass, every new check has been seen failing, and a second
`inventory` shows the bytes that remain.

## 3. Pre-register the ablation

Write these into the record before any run exists:

- **Tasks** — one or two real tasks from this repository's history, each as the
  request a user would type.
- **Rubric** — scored criteria with their points, plus probe tests the
  candidates never see, stress cases included.
- **Arms** — commits that differ only in agent-facing text. `full` is everything
  that survived step 2. `domain` keeps the root instructions and only the text
  stating facts about this product that the code cannot show. `minimal` keeps
  the root instructions alone, with no skills, rules, or docs. Make each other
  arm one commit on top of `full`, and skip an arm that would equal another.
- **Margin** — how many rubric points a larger arm must win by.

The prune rule is fixed. An arm's score is the mean over tasks of its median
run. Walking the arms from fewest bytes to most, a larger arm replaces the
smaller one only when it scores at least the margin higher.

```bash
python3 "$S" stage --arm full=<commit> --arm domain=<commit> --arm minimal=<commit> \
  --task <id> --replicates 3 --margin <points> --dir <directory outside the repository>
```

`stage` refuses arms that differ in anything but agent-facing text, and a
directory where a host would also load this repository's or a parent's
instruction files. It writes one single-commit checkout per run under
`runs/<opaque id>/` and the arms, margin, and key to `key.json`. Gate: `stage`
exited 0. From here the tasks, rubric, and margin are frozen; changing one
means staging again and discarding every run.

## 4. Run, audit, blind, grade

1. Run every `runs/<id>/` once in a fresh session started in that directory,
   with one model and one configuration for all, given only its task's request.
   No session sees the rubric, the probes, `key.json`, another run, or this
   repository. When the host cannot start independent sessions, hand over the
   staged directory, mark the eval unrun, and stop.
2. Audit each transcript. Record which agent-facing files a tool call opened; a
   file that only sat in the system prompt was loaded, not opened. A run that
   read anything outside its own directory is void: reset it to its first
   commit and run it again.
3. `python3 "$S" blind --dir <directory>` writes `blinded/<id>.patch` with no
   branch name, hash, commit message, or file that differs between arms.
4. Run the probe tests in every run directory. Give the rubric, the blinded
   patches, and any built artifacts under the same ids to a judge on a
   different model than the candidates, from another vendor when one is
   available. The judge never sees `key.json` or an arm name. Write each run's
   total to `scores.json` as `{"<id>": <points>}`.

## 5. Apply the verdict

`python3 "$S" verdict --dir <directory> --scores scores.json` unblinds the
scores, prints the scorecard, and names the arm to keep. Fast-forward the
working branch to that arm's commit, which deletes exactly the text the rule
dropped. Do not rescue a file the rule dropped or drop one it kept.

Finish the record: the scorecard, the files no run opened, where extra text
helped or hurt with the run ids that show it, and what was deleted. A failure
seen in two or more runs becomes a test or lint that fails on it, never a new
paragraph.

## Refusals

- Do not delete the prose for an enforceable claim before its check has been
  seen failing.
- Do not change the tasks, the rubric, or the margin after staging.
- Do not show a candidate the rubric, the probes, the key, or another run, and
  do not show the judge the key or an arm name.
- Do not delete judgment text on an eval that did not run.
- Do not answer a failure the eval exposed with a new instruction paragraph.
- Do not push.

## Integration

**Pairs with:** `swarm` to run the replicates and the judge on separate routes,
and `skill-forge` with `skill-audit` when a deleted skill belongs to a
repository under the skill contract.

**Use instead of:** `reflect` when the input is text that already exists rather
than a lesson just learned, and `skill-audit` when the question is whether a
package's text helps rather than whether its shape is valid.

**Reply:** the bytes before and after; each check added and the violation it was seen failing on; the tasks, rubric, arms, and margin as registered; the scorecard and the arm kept; the files no run opened; where extra text helped or hurt; what was deleted; and anything unrun or void.
