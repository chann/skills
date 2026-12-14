---
name: effective-writing
description: Use when drafting or revising prose whose claims must match the evidence, such as a report, PR description, design doc, incident write-up, review comment, or message, including "이 보고서 근거 없는 주장 걸러줘", "이 메모로 PR 설명 초안 써줘", "주장이 과한지 보고 다시 써줘", "글 구조 잡아서 다시 써줘", "draft this report from these notes", "check this doc for unsupported claims", "/effective-writing", or "$effective-writing". Covers Korean and English. Returns the text and a list of every claim it cut, narrowed, or flagged, plus the evidence still missing. For wording-only polish that keeps the content fixed use unslop, and for creating or syncing the README, ARCHITECTURE, or USAGE set use gen-docs.
---

# Effective Writing

Draft or revise Korean and English prose so that every claim matches the
evidence the writer has. This skill decides what the text says. Wording polish
comes last and belongs to `unslop`.

## Hard rules

- Never invent a fact, number, date, name, quote, source, URL, or citation.
  When a claim has no evidence, narrow it, label it as the writer's judgment,
  flag it, or cut it.
- To flag a claim, either leave it out of the text or write it as a plain
  sentence that says it is unconfirmed ("원인은 아직 확인하지 못했다"), and
  list it in the reply as missing evidence. Never mark it with a bracket
  placeholder such as `[source needed]`.
- Every content change is reported. Each claim you cut, narrow, soften, or
  flag, and each section you move or delete, appears in the reply with its
  reason. A silent content edit is a defect.
- When the user says the content must not change ("내용은 바꾸지 마"), change
  no claim. List the unsupported claims in the reply as questions and leave
  the wording to step 6.
- Keep code, identifiers, commands, numbers, quotes, links, and established
  technical terms exactly as the source has them.
- Never translate. Korean stays Korean and English stays English, including
  inside mixed text.
- Never overwrite a source file. When the input is a file, save the revision
  beside it (`report.md` → `report.revised.md`) and report that path. Edit the
  file itself only when the user explicitly asks for that ("파일 직접 고쳐줘",
  "edit it in place"); "rewrite this file" alone is not that request.

## Load the rules

Read the references before writing, and apply them per passage: a Korean
sentence gets the Korean rules, an English sentence the English rules.

| Text | References |
| --- | --- |
| Any | [`references/base-writing.md`](references/base-writing.md) |
| Korean passages | add [`references/ko-writing.md`](references/ko-writing.md) |
| English passages | add [`references/en-writing.md`](references/en-writing.md) |
| Technical text (design doc, PR description, incident report, README, runbook, API doc, code review comment) | add [`references/tech-writing.md`](references/tech-writing.md) |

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

   The writer's notes support what the writer did or decided. They support a
   result ("fixed", "faster", "no regressions") only when they include the
   run, number, or record behind it; otherwise write the result as the
   writer's report and list the missing record.

   Do not write the text until every `unsupported` claim is cut or flagged and
   every `narrow` claim is rewritten to what the material supports.
3. **Choose the structure** from the genre list in `base-writing.md` section 6,
   or `tech-writing.md` section 5 for technical genres. Leave out a section
   the material cannot fill and list the gap as a question in the reply. When
   revising, keep the author's order and headings unless the genre or the user
   calls for a change. Then apply the paragraph test in `base-writing.md`
   section 5.
4. **Write or revise** with the language and domain references.
5. **Run the checker** on the result:
   `python3 <skill-dir>/scripts/lint_prose.py <file>`, where `<skill-dir>` is
   the folder that holds this file, or pass `-` and pipe the text in. Fix every
   `error` in text you wrote. A placeholder that was already in the source
   stays and goes on the missing-evidence list. Fix each `warn`, or keep it
   with a one-sentence reason for the reply. Do not return the text while an
   `error` you could fix remains. If the checker cannot run, check by hand
   against `base-writing.md` section 9 and say so in the reply.
6. **Optional wording pass.** If `unslop` is among the skills this runtime
   lists, run it over only the text this skill wrote. Do not install, fetch,
   or require it; if it is absent, continue with the rules you have. After the
   pass, rerun step 5 and confirm that no claim from step 2 changed.
7. **Self-check** with the list at the end of `base-writing.md`.

## Out of scope

- Wording-only polish where the content must not change: `unslop`. When
  invoked for it anyway, follow the hard rule above and name `unslop`.
- Creating or syncing a project's README, README.ko, ARCHITECTURE, and USAGE
  set with the code: `gen-docs`. Checking the claims in one existing README
  stays here.
- Summaries of a plan, spec, or code change: `plan-summary`, `diff-summary`.
- Translation, spelling-only proofreading, and languages other than Korean and
  English.

**Reply:** the text, or the path where it was saved. Then a short list of
content changes, each with its reason ("cut: no source in the notes",
"narrowed: the benchmark covers only Linux", "flagged: needs the incident
ticket", "moved: the conclusion to the top"). Then the evidence still missing,
written as questions the writer can answer. Then the checker result: `clean`,
or each kept warning with its reason. Use the user's language and plain words,
not the labels from step 2. If nothing needed a claim or structure change, say
so and leave the text alone.
