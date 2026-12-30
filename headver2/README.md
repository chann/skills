# headver2

[한국어](README.ko.md) · [← back to main](../README.md)

Version a project as `{head}.{yearweek}.{patch}`. `1.2653.4` is head 1, ISO
week 53 of 2026, and the fifth version issued in that week. `patch` restarts at
0 every ISO week, and only a person raises `head`. The skill adds the version
script, wires it into the build, moves a project over from another scheme
without the new version sorting below the old one, and issues versions.

## Installation

Global:

```bash
npx skills add -y -g chann/skills --skill headver2
```

Project-local:

```bash
npx skills add chann/skills --skill headver2
```

## Usage

| Claude Code | Codex | Action |
| --- | --- | --- |
| `/headver2 [request]` | `$headver2 [request]` | Add HeadVer2 to a project, move it over, issue the next version, or explain one |

Natural requests work too, for example "add HeadVer2" or "bump the version" in
a project that has a `.headver2` file.

## The script

`scripts/headver2.sh` needs only a POSIX shell and `date`. It keeps its state in
`.headver2` in the current directory.

| Command | Result |
| --- | --- |
| `sh scripts/headver2.sh init 0 Asia/Seoul` | Create `.headver2` with a head and a time zone |
| `sh scripts/headver2.sh next` | Print the coming version and change nothing |
| `sh scripts/headver2.sh bump` | Issue a version and record it |
| `sh scripts/headver2.sh current` | Print the last issued version |

## Choosing the head

A new version must sort above every version already released. With nothing
released, start at 0. A project that releases `{head}.{yymmdd}.{patch}` takes
the last released head plus 1, because a four-digit week sorts below a six-digit
date. Any other scheme takes the last released major plus 1; the skill covers
the two cases that may keep their number.

## Limits

- The version says nothing about compatibility. Do not use it for a library
  whose users depend on SemVer ranges such as `^1.2.0`.
- A version is issued once. When the clock is in an earlier week than the last
  issued version, the script stops.
- Committing, tagging, and pushing a release belong to `git-commit`.

## Package layout

```text
headver2/
├── .claude-plugin/plugin.json
├── commands/headver2.md
├── skills/headver2/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── evals/evals.json
│   └── scripts/headver2.sh
├── README.md
└── README.ko.md
```

## Requirements

- An agent platform that supports skills
- A POSIX shell with `date` and the system time zone database, as on macOS and Linux

## License

MIT
