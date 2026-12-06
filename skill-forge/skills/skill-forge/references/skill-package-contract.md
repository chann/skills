# Skill Package Contract

Every packaged skill in this repository obeys the same nine rules. They exist so
a user can predict how any skill is invoked, what it ships, and where it is
documented, without reading its source. `skill-audit` is the executable form of
this document; when the two disagree, fix both in the same change.

A **plugin** is a top-level directory with `.claude-plugin/plugin.json`. A
**skill** is a directory under `<plugin>/skills/`. A plugin may own many skills.

## C1 — Names agree

A skill lives at `<plugin>/skills/<name>/SKILL.md`, and its frontmatter `name`
equals the directory name. The name is the selector: `/<name>` in Claude Code,
`$<name>` in Codex. Use lowercase kebab-case.

Pick a plain name that says what the skill does, not wordplay. A reader should
guess the job from the name alone: `catchup`, `diff-summary`, `git-merge`.

## C2 — Description grammar

`description` is one paragraph, at most 1024 characters, that:

- opens with `Use when` or `Use only when`;
- includes a natural Korean request for each `Use when` skill, preferably early
  enough to convey both the task and its object in a short preview;
- contains both the `/<name>` and `$<name>` selector tokens; and
- disambiguates from sibling skills when a near neighbour exists
  (`For defects use interrogate`); and
- parses as YAML: an unquoted value keeps `: ` (colon then space) and ` #`
  (space then hash) out of it. An installer skips a skill whose frontmatter
  does not parse, and a ` #` silently cuts the description short. The same
  holds for a command file's `description`.

The description is the only text the model sees before deciding to load the
skill. `references/description-grammar.md` covers how to write one that fires on
the right requests and stays quiet on the wrong ones.

## C3 — Invocation mode is declared

The opening clause and the frontmatter flag must agree:

| Opening | `disable-model-invocation` | Meaning |
|---|---|---|
| `Use when` | omitted | The model may choose this skill from the user's phrasing. |
| `Use only when` | `true` | The skill runs on its explicit selector and nothing else. |

Reserve `Use only when` for selector aliases and workflows that must never start
on their own. A skill that accepts any natural-language trigger is `Use when`,
even when that trigger requires an explicit request.

## C4 — Codex descriptor

`skills/<name>/agents/openai.yaml` publishes the Codex interface:

```yaml
interface:
  display_name: "Title Case Name"
  short_description: "One line, at most 90 characters, no trailing period"
  default_prompt: "Use $<name> to ..."
```

`default_prompt` must contain `$<name>`; it is what a user runs when they pick
the skill from a list with no other context.

For a selector-only skill, add this top-level block alongside `interface`.
Skills that accept natural language use the default value of `true`.

```yaml
policy:
  allow_implicit_invocation: false
```

## C5 — Slash command

`<plugin>/commands/<name>.md` exists with a `description` in its frontmatter,
and adds `argument-hint` when the skill takes an argument. The body tells the
agent which skill to use and restates the constraints that must survive the
command layer. A command file may be a selector alias for another skill (`gcpr` for
`git-commit push realtime`); when it is, it names that skill in its first line.

## C6 — Evals

`skills/<name>/evals/evals.json` ships with the skill:

```json
{
  "skill_name": "<name>",
  "evals": [
    {
      "id": 1,
      "prompt": "what a user would type",
      "expected_output": "what a correct run produces",
      "files": [],
      "assertions": ["one checkable behavior", "another checkable behavior"]
    }
  ],
  "routing": [
    {"prompt": "첨부한 설계 문서의 범위와 미정 사항을 요약해줘.", "expected_skill": "plan-summary"},
    {"prompt": "이번 PR에서 달라진 동작만 요약해줘.", "expected_skill": "diff-summary"}
  ]
}
```

At least three evals, each with at least two assertions. Write assertions about
behavior that would break if the skill were followed sloppily — the gates,
refusals, and orderings — not about prose the model happens to emit. Cover the
happy path, one boundary or refusal case, and one case where a sibling skill
would be the wrong choice.

Use `routing` for Korean **first requests** in a fresh session. Include a
positive in the skill's invocation mode and a nearby request that belongs
elsewhere. A selector-only positive starts with the host's selector and takes
Korean arguments. Its bare-language counterpart must have another owner or
`null`. For a natural skill include a positive phrased without a selector.
`expected_skill` names the first packaged skill to load. Use `null` when none
applies. Record `expected_mode` when the choice changes what the agent may do.
List any side effects the trial must exclude in `forbidden_actions`, for
example `["push", "merge", "deploy"]` for a local-only commit.
Keep follow-up conversations in `evals`, with their starting context.

The audit checks this corpus and the descriptor settings. To measure actual
selection, run the same first requests in clean host sessions, and count a
skill read or an invocation event. Mark a copied control with
`"wording": "verbatim"` and score it separately from fresh paraphrases.
For side effects, use a disposable target and inspect the
actions taken as well as which skill loaded.

## C7 — Catalog and locales

The name appears in `website/src/data/skills.ts`, either as a catalog `id` or in
another skill's `aliases`. Every catalog id has `summary`, `whenToUse`, and
`result` in all four locale files: `ko`, `en`, `jp`, `cn`.

Translate presentation copy. Never let a locale describe a capability or an
invocation rule the skill does not have.

## C8 — Plugin manifest

`<plugin>/.claude-plugin/plugin.json` carries `name` (equal to the directory),
`description`, and `version`. Bump the version when the plugin's skills change
behavior.

## C9 — Published counts

Root `README.md`, `README.ko.md`, `USAGE.md`, and `ARCHITECTURE.md` publish the
same two numbers as the tree:

- **workflows** — catalog ids in `website/src/data/skills.ts`;
- **selectors** — `SKILL.md` files under `*/skills/*/`.

Selector aliases raise the selector count without raising the workflow count.
`website/scripts/verify-catalog.mjs` and
`website/scripts/generate-social-cards.mjs` carry the same numbers.

## Running the audit

```bash
python3 skill-forge/skills/skill-audit/scripts/audit_skills.py --root .
python3 skill-forge/skills/skill-audit/scripts/audit_skills.py --skill diff-summary
python3 skill-forge/skills/skill-audit/scripts/audit_skills.py --format markdown
```

The script exits non-zero when any rule fails, so it works as a pre-merge gate.
`tests/test_skill_contract.py` runs it over this repository.
