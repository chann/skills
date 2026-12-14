---
name: gen-docs
description: Use when project documentation needs updating to match the code, including "개발 문서를 지금 코드에 맞춰줘", "새 팀원의 온보딩 문서에 설치·실행 방법을 업데이트해줘", "리드미 갱신해줘", "README 갱신해줘", "설치 문서를 지금 코드에 맞춰줘", or "refresh the developer docs". Creates, refreshes, reorganizes, translates, or syncs README, README.ko, ARCHITECTURE, or USAGE documentation while preserving existing prose. Select with "/gen-docs" or "$gen-docs". For a summary of a plan or spec use plan-summary. For wording edits alone use unslop. For checking whether claims in other prose match their evidence use effective-writing.
---

# Documentation Generator

## Overview

Generate or update the four-doc project documentation set: `README.md`, `README.ko.md`, `ARCHITECTURE.md`, and `USAGE.md`.

**Core principle:** `README.md` is the front door. Keep it short, link to deeper docs, preserve human prose, and write only after the user has seen the diff.

**REQUIRED BACKGROUND: Use writing-skills** before editing this skill itself. New skill behavior must be tested with baseline failures first.

## Document Contract

| File | Role |
|---|---|
| `README.md` | English front door: pitch, highlights, primary install path, one quick start, links to deeper docs, license |
| `README.ko.md` | Faithful Korean mirror of `README.md`; preserve code, commands, flags, file names, and proper nouns verbatim |
| `ARCHITECTURE.md` | Components, responsibilities, data flow, directory map, design decisions |
| `USAGE.md` | Detailed install, command/API reference, configuration, examples, troubleshooting |

Omit sections with no evidence. Do not invent support matrices, flags, environment variables, or architecture claims.

## Workflow

1. Resolve the target root from arguments or cwd.
2. Detect which of the four docs exist and which are missing.
3. Confirm the target set with the user.
4. Run hybrid analysis:
   - Main agent reads manifests, top-level tree, existing docs, LICENSE, CI, and remote URL.
   - For larger projects, dispatch parallel Explore subagents for component map, entrypoints and flags, configuration, and examples.
   - For small projects, do the same probes inline.
5. Build one project model: name, pitch, install, quick start, components, data flow, directory map, command/API reference, configuration, examples, troubleshooting, license.
6. Render from templates in `templates/`.
7. Merge existing files in place.
8. Show per-file diffs and wait for confirmation.
9. Write only confirmed docs.

## Natural Korean Prose

Write newly authored `README.ko.md` text as plain, concrete Korean prose. Use
direct sentences; avoid translation-like rhythm, vague AI filler, and internal
method vocabulary. Preserve facts, numbers, dates, proper nouns, code
identifiers, commands, quotes, links, and the faithful relationship with
`README.md`. Never rewrite preserved custom prose merely to change its style.

This selector is self-contained. If the runtime already exposes
`unslop`, it is an optional final pass over only the newly
authored Korean draft before showing the diff. Do not install, fetch, or
require it. If it is absent or unreadable, continue silently with the rules
above and complete the documents. After an optional pass, run the normal
validation and faithful-mirror check again. The pass may change wording only,
never evidence, fixed template structure, or preserved prose.

## Update-in-Place Rules

- Parse existing docs by `#` and `##` headings.
- Replace derivable sections: install, quick start, command reference, configuration, directory structure, version, badges.
- Preserve unknown custom prose verbatim.
- Preserve any section containing `<!-- doc-skill:keep -->`, even if it is normally derivable.
- Insert missing canonical sections in template order.
- Never delete a target document.
- Never modify files outside `README.md`, `README.ko.md`, `ARCHITECTURE.md`, and `USAGE.md`.

## Safety

- Show diffs before writing.
- Get explicit confirmation before writing.
- Never embed secret values found in `.env`, credentials, keys, tokens, or local config.
- Mention uncertain findings as uncertain instead of filling gaps with guesses.
- Do not run the target project unless the user asks; static analysis is enough for v1.

## Baseline Failures

These are the baseline failures this skill exists to prevent:

| Failure observed without the skill | Required behavior with this skill |
|---|---|
| README becomes a dumping ground for install, usage, architecture, and troubleshooting | Keep README as the front door and move depth to `USAGE.md` / `ARCHITECTURE.md` |
| Existing hand-written sections are overwritten | Merge by heading and preserve unknown custom prose |
| Korean README is skipped or drifts from English | Render `README.ko.md` as a faithful mirror whenever `README.md` changes |
| Agent writes files immediately | Show per-file diff and wait for confirmation |
| Agent writes extra docs or edits unrelated files | Restrict writes to the four target docs |

## Common Mistakes

- Duplicating the same usage reference in README and `USAGE.md`.
- Translating commands or flags in `README.ko.md`.
- Treating an absent config file as proof there is no configuration surface.
- Claiming every dependency is part of the public architecture.
- Skipping the diff because the generated docs look obvious.
