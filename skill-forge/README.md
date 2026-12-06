# skill-forge

[한국어](README.ko.md) · [← back to main](../README.md)

Author skill packages against one contract, and prove every packaged skill still
satisfies it. `skill-forge` writes the package; `skill-audit` checks it;
`reflect` turns what a session taught into a lasting change;
`prune-instructions` cuts agent-facing text down to what earns its context.

## Why it is different

A skill is easy to start and easy to leave half-finished. The `SKILL.md` reads
well, and then the Codex descriptor is missing, the slash command was never
added, the website catalog still lists the old name, and one locale describes a
capability the skill does not have.

This plugin makes that state detectable. Nine rules cover naming, the invocation
grammar, the Codex descriptor, the slash command, evals, catalog and locale
parity, the plugin manifest, and the counts published in the root documentation.
[`skill-package-contract.md`](skills/skill-forge/references/skill-package-contract.md)
states them; [`audit_skills.py`](skills/skill-audit/scripts/audit_skills.py) is
their executable form and exits non-zero, so it works as a merge gate.

## Installation

Global:

```bash
npx skills add -y -g chann/skills --skill skill-forge --skill skill-audit --skill reflect --skill prune-instructions
```

Project-local:

```bash
npx skills add chann/skills --skill skill-forge --skill skill-audit --skill reflect --skill prune-instructions
```

## Usage

| Claude Code | Codex | Action |
|---|---|---|
| `/skill-forge [request]` | `$skill-forge [request]` | Create or repair a skill package, then publish and prove it |
| `/skill-audit [skill or path]` | `$skill-audit [skill or path]` | Report every packaged skill that violates the contract |
| `/reflect [session \| repo]` | `$reflect [session \| repo]` | Turn lessons from the session or repository history into enforcement, after your approval |
| `/prune-instructions` | `$prune-instructions` | Replace agent-facing text with checks, then keep only what a blinded ablation proves |

Examples:

```text
/skill-forge add a skill that turns a failing CI run into a triage note
$skill-forge rename gen-docs to project-docs
/skill-audit
$skill-audit diff-summary
/reflect
$reflect repo
/prune-instructions
$prune-instructions
```

Run the auditor directly when you want it in CI:

```bash
python3 skill-forge/skills/skill-audit/scripts/audit_skills.py --root .
python3 skill-forge/skills/skill-audit/scripts/audit_skills.py --format markdown
```

## The contract

| Rule | What it holds |
|---|---|
| C1 | Directory, path, and frontmatter name agree |
| C2 | The description opens correctly, carries both selectors, and includes a Korean request for a natural-language skill |
| C3 | `Use only when` and `disable-model-invocation: true` imply each other |
| C4 | The Codex descriptor invokes `$name` and its implicit-invocation policy agrees with the skill |
| C5 | A slash command exists with a description |
| C6 | Three or more workflow evals with two assertions each, plus matched and excluded Korean first requests |
| C7 | The website catalog and all four locales carry the skill |
| C8 | The plugin manifest has a name, description, and version |
| C9 | Root documentation publishes the same counts as the tree |

## Reflect

`reflect` collects what a session, or a repository's recent history, taught:
corrections, quirks the agent had to discover, checks that were skipped, skills
that should have fired. It keeps only lessons that will still hold in six months
and routes each to the strongest place that works — a script, lint, test, or
hook first; then an edit to the skill that owns the behavior; the agent
instruction file last. It presents Accepted, Rejected, and Backlog and edits
nothing until you approve.

## Prune instructions

`prune-instructions` inventories every instruction, rule, skill, command, and
doc file by byte size and classifies each claim. It deletes what restates the
code, and deletes the prose for an enforceable claim only after the new lint,
type, or test has been seen failing. What is left to judgment goes through a
blinded ablation whose tasks, rubric, arms, and margin are fixed before the first
run; a larger arm wins only by at least the margin. If the eval does not run, no
judgment text is deleted. It takes no argument, works on a local branch, never
pushes, and leaves a record with the scorecard under `.instruction-audits/`.

## Package layout

```text
skill-forge/
├── .claude-plugin/plugin.json
├── commands/skill-forge.md
├── commands/skill-audit.md
├── commands/reflect.md
├── commands/prune-instructions.md
├── skills/skill-forge/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── evals/evals.json
│   └── references/
│       ├── skill-package-contract.md
│       └── description-grammar.md
├── skills/skill-audit/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── evals/evals.json
│   └── scripts/audit_skills.py
├── skills/reflect/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── evals/evals.json
├── skills/prune-instructions/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── evals/evals.json
│   └── scripts/prune_instructions.py
├── README.md
└── README.ko.md
```

## Requirements

- An agent platform that supports skills
- `python3` for the auditor and `prune-instructions` (standard library only)

## License

MIT
