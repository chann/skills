---
description: Commit changes as Conventional Commits — once, with push, as verified checkpoints while working, with a final merge into main and one deployment, or rewrite messy commit subjects
argument-hint: "[push | deploy] [realtime] [merge-main] | rewrite [range]"
---

Use the **git-commit** skill. `$ARGUMENTS` selects the mode: none, `push`,
`realtime`, `push realtime`, `push realtime merge-main`, `deploy`, or `rewrite [range]`.

Resolve and state the mode before any Git command, taking the less far-reaching
mode when the request is ambiguous. Honor exclusions, deferrals, and
conditions. Quoted Git operations need a separate instruction to carry them
out. If the selected mode conflicts with the authorized scope, report the
conflict before any Git command. Never infer `push` or `deploy` from silence.
Load the reference files that mode needs. Stage explicit paths only, never
`git add .`, never bypass hooks, exclude suspected secrets (the exact basename
`.env.example` is a public template), and show the plan before the first commit.
Never force-push. Stop on a rejected push or a moved
upstream. Checkpoint modes commit only verified, outcome-based units; `deploy`
merges into the default branch at the end, pushes it, and deploys that commit once
using only documented repository deployment settings, then confirms it.
