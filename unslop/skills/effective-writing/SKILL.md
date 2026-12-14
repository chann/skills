---
name: effective-writing
description: Use when drafting or revising prose whose claims must match the evidence, such as a report, PR description, design doc, incident write-up, review comment, or message, including "이 보고서 근거 없는 주장 걸러줘", "이 메모로 PR 설명 초안 써줘", "주장이 과한지 보고 다시 써줘", "글 구조 잡아서 다시 써줘", "draft this report from these notes", "check this doc for unsupported claims", "/effective-writing", or "$effective-writing". Covers Korean and English. Returns the text and a list of every claim it cut, narrowed, or flagged, plus the evidence still missing. For wording-only polish that keeps the content fixed use unslop, and for the README, ARCHITECTURE, or USAGE set use gen-docs.
---

# Effective Writing

Draft or revise Korean and English prose so that every claim matches the
evidence the writer has. This skill decides what the text says. Wording polish
comes last and belongs to `unslop`.

## Hard rules

- Never invent a fact, number, date, name, quote, source, URL, or citation.
  When a claim has no evidence, narrow it, label it as the writer's judgment,
  or cut it.
- Every content change is reported. Each claim you cut, narrow, soften, or
  flag appears in the reply with its reason. A silent content edit is a defect.
- Keep code, identifiers, commands, numbers, quotes, links, and established
  technical terms exactly as the source has them.
- Never translate. Korean stays Korean and English stays English, including
  inside mixed text.
- Never overwrite a source file the user did not ask you to change. When the
  input is a file, save the revision beside it (`report.md` →
  `report.revised.md`) and report that path.

## Load the rules

Read the references before writing, and apply them per passage: a Korean
sentence gets the Korean rules, an English sentence the English rules.

| Text | References |
| --- | --- |
| Any | [`references/base-writing.md`](references/base-writing.md) |
| Korean passages | add [`references/ko-writing.md`](references/ko-writing.md) |
| English passages | add [`references/en-writing.md`](references/en-writing.md) |
| Technical text (design doc, PR description, incident report, README, runbook, API doc, code review comment) | add [`references/tech-writing.md`](references/tech-writing.md) |

Later files add to `base-writing.md`; none of them overrides it.

## Workflow

1. **Fix the frame.** Before the first sentence, settle the genre, the reader,
   the medium (plain text, Markdown, a PR body, a chat message), and the
   evidence boundary: which material is in hand and whether you may look up
   more. When the user did not say, use only the material provided and say so
   in the reply. Do not start drafting until the evidence boundary is fixed.
2. **List the claims.** For a revision, list every claim in the text that a
   skeptical reader could question. For a draft, list the claims you intend to
   make. Mark each one:
   - `supported`: the material says this.
   - `narrow`: the material supports only a smaller claim.
   - `judgment`: the writer's own view, which the text must present as a view.
   - `unsupported`: nothing in hand supports it.

   Do not write the text until every `unsupported` claim is cut or flagged and
   every `narrow` claim is rewritten to what the material supports.
3. **Choose the structure** from the genre list in `base-writing.md`, then
   apply the paragraph test there: every paragraph tells the reader something
   about the subject. A sentence that only describes the document ("this
   section covers…") goes unless an exception in that file keeps it.
4. **Write or revise** with the language and domain references.
5. **Run the checker** on the result:
   `python3 scripts/lint_prose.py <file>`, or pass `-` and pipe the text in.
   Fix every `error`. Fix each `warn`, or keep it only when you can say why
   in one sentence. Do not return the text while an `error` remains.
6. **Optional wording pass.** If the runtime already exposes `unslop`, run it
   over only the text this skill wrote. Do not install, fetch, or require it;
   if it is absent, continue with the rules you have. After the pass, rerun
   step 5 and confirm that no claim from step 2 changed.
7. **Self-check** with the list at the end of `base-writing.md`.

## Out of scope

- Wording-only polish where the content must not change: `unslop`.
- A project's README, README.ko, ARCHITECTURE, and USAGE set: `gen-docs`.
- Summaries of a plan, spec, or code change: `plan-summary`, `diff-summary`.
- Translation, spelling-only proofreading, and languages other than Korean and
  English.

**Reply:** the text, or the path where it was saved. Then a short list of
content changes, each with its reason ("cut: no source in the notes",
"narrowed: the benchmark covers only Linux", "flagged: needs the incident
ticket"). Then the evidence still missing, written as questions the writer can
answer. Use the user's language and plain words, not the labels from step 2.
If the text needed no content change, say so and leave it alone.
