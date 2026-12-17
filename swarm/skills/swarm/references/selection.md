# Choosing a route

The helper checks the plan. It does not rank models. Ranking is a judgment
made from the transcripts collected in `routes.md`, then recorded so the
judgment can be rejected when it breaks a rule.

## Plan file

```json
{
  "task": "code_review",
  "speed": "normal",
  "distinct_vendors": true,
  "exclude_vendors": [],
  "include_vendors": [],
  "require_vision": false,
  "steps": [
    {
      "task_id": "review",
      "route_id": "claude-code/anthropic/claude-opus",
      "vendor": "anthropic",
      "vision": true,
      "rationale": "Code review is the task. Opus is the strongest authenticated Claude model and the weekly bucket is under the cap.",
      "quota_note": "weekly all-models 40% used",
      "quota_source": "/absolute/path/usage.txt",
      "fallbacks": ["claude-code/anthropic/claude-sonnet"]
    }
  ]
}
```

`task` is one of `code_review`, `security_audit`, `architecture`, `debugging`,
`ui_debugging`, `frontend`, `code_generation`, `refactoring`, `testing`,
`prose`, `documentation`, `survey`, or `general`.

`quota_note` is either the literal `unknown` or a sentence whose numbers all
appear in `quota_source`. The rationale is at least 40 characters and has to
say why this route fits the task. When `require_vision` is set, every step
needs `"vision": true` and the rationale has to say so. When `speed` is `fast`
or `urgent`, the rationale has to say so.

## Rules that outrank a hunch

- Size the model to the unit, not to the whole job, and take the cheapest
  authenticated model that still meets the unit's bar:

  | Unit | Model |
  |---|---|
  | Mechanical: a lookup, a rename, a format pass, a doc sync, an edit a script could make | The fastest model that can use tools, such as a `haiku`, `flash`, `mini`, or `fast` id |
  | Scoped work: one module's feature or fix, tests, a refactor (`code_generation`, `testing`, `refactoring`, `frontend`, `documentation`) | A mid-tier coding model |
  | Judgment: `architecture`, `security_audit`, `debugging` diagnosis, a `code_review` that gates a merge | The strongest authenticated model |

  Every unit still needs quota headroom. A tight account may remove a route. It
  may not silently replace a vendor's top model with a weaker model of the
  same vendor when the user asked for that vendor's best.
- A UI mock, a screenshot, or a browser capture requires vision. Do not send
  those tasks to a text-only model.
- `fast` and `urgent` break close calls toward the model that answers sooner.
  They do not override a clearly better fit.
- When two routes are otherwise tied, prefer the one released more recently.
  An unknown release date is a tie, not a penalty and not a bonus. Say when
  recency decided the call.
- Checks use different vendors: every race arm, and a review of another
  unit's work. That is what makes the second step a check rather than a second
  draw from the same model. Partition slices do not check each other, so a
  plan of slices sets `distinct_vendors` to false and each slice takes the
  model its unit needs. A review of those slices runs as a later plan on
  another vendor. Also set it to false when the user required one vendor or
  named one model as the worker.
- A fallback handles `quota`, `auth`, or `unavailable` for that step. It does
  not replace a later planned step. It stays on the same vendor unless
  `include_vendors` lists the other vendor, and it cannot reintroduce a vendor
  in `exclude_vendors`.
- `pin_model` forces every step onto that model id. Use it when the user named
  one model, not when they asked for a second opinion. Slices may then repeat
  the route. Leave `fallbacks` empty, and when the model is unavailable report
  that instead of running another one.
- At most four steps. Split a larger fan-out into a later run.
- Do not dispatch a heavy task onto a pool whose remaining quota cannot finish
  it, even when the percentage still looks full because the pool itself is
  tiny. If the transcript does not show remaining capacity, say `unknown` and
  do not pretend the pool is large.

## One vendor

One agent can still carry several models: Claude Code runs Opus, Sonnet, and
Haiku, and any of Claude Code, Codex, Pi, or pichan runs Ollama models. When
probe and the model lists leave a single vendor and the user named none,
partition units still go to workers on that vendor's models. A check does not:
do the race or the review in this session and say that no second vendor was
usable.

## A named model on several agents

An Ollama tag runs on Claude Code, Codex, Pi, and pichan. Use the agent the
user named ("코덱스로 딥시크", "pichan에서"). Otherwise pick per unit:

| Unit | Agent | Why |
|---|---|---|
| Writes files | Codex, then Claude Code | Codex's sandbox confines writes to `--cwd`; Claude Code keeps edits in its working directories. Pi and pichan can write anywhere. |
| Read-only, no shell | Claude Code, then Pi | Both can switch tools off (`tools_enforced: true`). |
| Asked for pichan's workflow | pichan | Its workflow tool comes with `--allow-shell`. |

The vendor is the model's maker on every agent, so a race of one tag on two
agents is one vendor and is rejected.

## Races

A race runs the identical brief on two to four routes. Each arm is an
independent step, so each arm sits on a different vendor unless the user
forced one. Declare the selection rule in the plan's rationale before any arm
runs:

- `first pass`: the first arm that answers `PASS` with its required evidence
  wins; later arms still get read for issues.
- `rank all`: every arm is ordered, best first, with the reason for each place.
- `best of`: every arm is scored against the brief and one is kept.

Do not change the rule after reading the arms. When the arms are attempts at
one artifact that should be merged into one design, that is `arena`, not a
race.
