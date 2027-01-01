# dashboard-design

[한국어](README.ko.md) · [← back to main](../README.md)

Build or redesign a screen that puts metrics, charts, tables, and statuses
together. The skill first lists what the screen must say and where each value
comes from, then works through order, space, type, color, charts, and states,
and ends by checking that no value was lost or invented.

## Installation

Global:

```bash
npx skills add -y -g chann/skills --skill dashboard-design
```

Project-local:

```bash
npx skills add chann/skills --skill dashboard-design
```

## Usage

| Claude Code | Codex | Action |
| --- | --- | --- |
| `/dashboard-design [request]` | `$dashboard-design [request]` | Build a data screen, or redesign one from code, HTML, or a screenshot |

It also starts from a plain request such as "build an admin panel" or "show
revenue and orders on one screen", even when nobody says dashboard. `chann`
loads it for the same work.

## What you get

- The screen, built with the project's own framework and components.
- A source for every key value. A metric that no data supports is left out and
  named in the reply.
- For a redesign, what changed and why, and everything that was removed.
- The result of each check: values, 360 to 1440 px widths, themes, contrast, and
  keyboard use.

The product's design system decides the look when there is one. Otherwise
`assets/dashboard.css` supplies tokens and parts with light and dark values.

## Comparing before and after

```bash
python3 scripts/compare_content.py before.html after.html
```

The script lists words, numbers, links, field names, and test ids that one
rendered page has and the other does not. Exit status 0 means no difference, 1
means there are differences to fix or explain, and 2 means a file could not be
used. It does not see which label a number belongs to, so the skill also reads
each pair against its list.

## Limits

- Marketing pages and single forms are outside its scope.
- It does not correct your data. Values that look wrong are kept and reported.
- Without a browser, the visual checks are reported as `INCONCLUSIVE`.

## Package layout

```text
dashboard-design/
├── .claude-plugin/plugin.json
├── commands/dashboard-design.md
├── skills/dashboard-design/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── assets/dashboard.css
│   ├── evals/evals.json
│   ├── references/screen-parts.md
│   └── scripts/compare_content.py
├── README.md
└── README.ko.md
```

## Requirements

- An agent platform that supports skills
- Python 3.10+ for the comparison script, standard library only
- A browser the agent can drive, for the visual checks

## License

MIT
