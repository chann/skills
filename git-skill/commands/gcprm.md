---
description: Alias for `/git-commit push realtime merge-main` — push verified checkpoints, then merge into main, verify, and push main
argument-hint: "[task]"
---

Use the **git-commit** skill in mode `push realtime merge-main` for the requested work. Treat `$ARGUMENTS` as the task.

Example: `/gcprm 승인한 변경 진행해줘`.
Honor explicit exclusions and prerequisites in the task. If they conflict with the fixed mode, stop before any Git command and report the conflict.

Read the installed `git-commit` skill and every reference this mode loads
before any Git command. If the skill is missing or lacks the mode, stop and
report the required installation or update. Keep the mode fixed and follow
every Git and verification rule in the canonical workflow.

Push each verified checkpoint to the same-named remote feature branch.
After the task finishes, merge into the default branch (`main` or `master`),
verify the merged tree, and push it. Retain the feature branch. Never deploy;
`/gcprd` adds the deployment.
