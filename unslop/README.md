# unslop

[한국어](README.ko.md) · [← back to main](../README.md)

Rewrite AI-written Korean or English text so it reads like a person wrote it.
In Korean the skill replaces AI-flavored jargon (계약(contract), 엔벨로프(envelope),
패리티(parity), leaked framework vocabulary like "열린 노드가 없습니다") and
smooths translation-ese rhythm. In English it removes the usual tells: filler
openers, inflated vocabulary, "not just X but Y", forced lists of three, and
dash and bold overuse. It never changes what the text says.

> **Renamed from `human-friendly-writing`**, which handled Korean only. The
> Korean behavior is unchanged; English rules are new.

## Two skills in this plugin

| Skill | Owns | Changes content? |
|---|---|---|
| `unslop` | How the text reads: wording, rhythm, AI tells | Never |
| `effective-writing` | What the text claims: it drafts or revises Korean and English prose so every claim matches the evidence in hand | Yes, and it reports every change |

`effective-writing` lists each claim, cuts or narrows the ones the material does
not support, never invents a source, and runs a small prose checker script. It
returns the text (for file input, a sibling file such as `report.revised.md`),
every claim it cut, narrowed, or flagged with the reason, and the evidence still
missing as questions. When `unslop` is installed it may finish with a wording
pass. It covers Korean and English only. The README, ARCHITECTURE, and USAGE set
belongs to `gen-docs`.

## What unslop never changes

- Facts, claims, numbers, dates, proper nouns, code identifiers, quotes, links
- Established technical terms on the keep lists (API, 토큰, 프롬프트, 커밋,
  멱등, latency, cache, …)
- Sentences that already sound natural: no over-editing
- The language of any passage: it never translates
- Source files: a file input is rewritten to a sibling file, never overwritten

Unlisted Korean terms are replaced only when a three-part judgment test passes:
the word is a literal translation or one-off transliteration of an English
concept word, practitioners would not actually say it, and a natural
replacement preserves the exact meaning. Any doubt keeps the original term.

## How it picks rules

Language is detected per passage. Korean sentences get the Korean lexicon and
style rules; English sentences get a numbered rule list (`E1`–`E30`) whose ids
stay stable so other skills and replies can cite them. Mixed text is handled
sentence by sentence.

## Installation

Global:

```bash
npx skills add -y -g chann/skills --skill unslop
```

Project-local:

```bash
npx skills add chann/skills --skill unslop
```

Add `--skill effective-writing` to either command to install the second skill
too. Each skill works alone.

## Usage

| Claude Code | Codex | Action |
|---|---|---|
| `/unslop [text-or-file]` | `$unslop [text-or-file]` | Rewrite AI-written Korean or English text into natural prose without changing meaning |
| `/effective-writing [text-or-file] [notes]` | `$effective-writing [text-or-file] [notes]` | Draft or revise Korean or English prose so every claim matches its evidence, and list each claim cut, narrowed, or flagged |

Examples:

```text
/unslop docs/release-note.ko.md
$unslop 이 테스트는 응답 엔벨로프의 계약을 고정한다
$unslop unslop this README intro
$effective-writing docs/report.md
/effective-writing draft a PR description from these notes
```

Also triggers on phrases like *"AI 용어 없애줘"*, *"사람답게 다듬어줘"*,
*"make this sound human"*, and *"remove the AI tells"*. With no argument, the
skill rewrites the text already under discussion. The reply is the rewritten
text plus a short plain-language list of what kind of change was made, with rule
ids when asked, and a list of anything it left in place and flagged, such as an
unsourced claim or a placeholder. `effective-writing` also triggers on phrases like *"이 보고서
근거 없는 주장 걸러줘"* and *"check this doc for unsupported claims"*.

## Package layout

```text
unslop/
├── .claude-plugin/plugin.json
├── commands/unslop.md
├── commands/effective-writing.md
├── skills/unslop/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── evals/evals.json
│   └── references/
│       ├── english-rules.md
│       ├── slop-lexicon.md
│       └── style-rules.md
├── skills/effective-writing/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── evals/evals.json
│   ├── references/
│   │   ├── base-writing.md
│   │   ├── en-writing.md
│   │   ├── ko-writing.md
│   │   └── tech-writing.md
│   └── scripts/lint_prose.py
├── README.md
└── README.ko.md
```

## Requirements

- An agent platform that supports skills
- Korean or English source text (other languages are out of scope)
- Python 3 for the `effective-writing` prose checker

## License

MIT
