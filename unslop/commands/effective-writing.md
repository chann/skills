---
description: Draft or revise Korean or English prose so every claim matches its evidence, and list each claim cut, narrowed, or flagged.
argument-hint: "[text-or-file] [notes]"
---

Use the **effective-writing** skill to draft or revise prose so that every claim
matches the evidence in hand.

Input:
- Use `$ARGUMENTS` when it is non-empty: inline text, the path of a UTF-8 text
  file, or notes to draft from.
- Otherwise work on the text already under discussion.

Never invent a fact, number, source, quote, URL, or citation; narrow, label, or
cut a claim that has no evidence. List every claim you cut, narrowed, or
flagged, with its reason, and the evidence still missing. Keep code, numbers,
links, and established technical terms exactly as they are. Never translate.
When the input was a file, save the revision beside it (`report.md` becomes
`report.revised.md`). Edit the file in place only when the user explicitly asked
for that; "rewrite this file" alone is not that request.
