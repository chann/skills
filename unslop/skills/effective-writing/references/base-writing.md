# Base rules

Apply these to every passage in any language. The language and domain files
add to them and never override them.

## 1. Frame

Settle five things before drafting:

- **Genre**: report, analysis, recommendation, summary, message, review
  comment, or a technical document from `tech-writing.md`.
- **Reader**: what they already know and what they will do after reading.
- **Medium**: plain text, Markdown, a PR body, a chat message, an email, or a
  slide. The medium decides headings, lists, and length.
- **Evidence boundary**: the material in hand, and whether you may look up
  more. When the user did not say, use only the material provided.
- **Claim types**: fact, measurement, interpretation, estimate,
  recommendation, opinion, or instruction. Each needs a different kind of
  support.

## 2. Evidence

- A claim a skeptical reader could question needs a place in the material
  that says it. Check that the place says exactly this, not something smaller
  or nearby.
- A paraphrase stays inside what the source says. An inference beyond it is
  presented as the writer's inference.
- Name the source when the reader would ask "says who". One source stays one
  source: it does not become "experts agree" or "studies show", and two
  sources are not a consensus.
- When the material does not settle a claim, narrow it to what is supported,
  state that it is unknown, or cut it. Never fill the gap with a plausible
  generality.
- "Tested", "measured", and "verified" need the run or record behind them.
  Without one, write that it was not verified.

## 3. Claim strength

Match the verb to the evidence. Strong verbs (proved, guarantees, eliminated,
always, transformed) need evidence of that strength. Otherwise use the verb the
evidence supports (measured, observed, reported, estimated, is consistent
with, in these N cases). The language files list verbs for each language.

Do not give an ordinary fact a larger meaning, such as historic, pivotal, or
game-changing, that no source states. Do not add sections whose only job is to
assert importance ("Significance", "Future outlook", "Challenges and future
directions") unless the genre requires them and they hold specific, sourced
content.

## 4. Citations

- Never invent a URL, title, author, date, version, DOI, page number, or quote.
- Cite the place that supports the claim: a section, page, line, or commit. A
  source that is merely on the same topic does not support the claim.
- Open a link before citing it when your tools allow. When they do not, say
  in the reply that the link was not checked.
- Links stay as the source has them. Report tracking parameters such as
  `utm_source` in the reply instead of editing the link.

## 5. Paragraphs

Test every sentence: does it tell the reader something about the subject (an
event, a number, an actor, a mechanism, a condition, a limit, an example, a
decision, the writer's judgment), or does it only describe the document ("this
section covers", "as mentioned above", "let's take a closer look")? A sentence
of the second kind goes. Four kinds may stay:

1. A sentence that heads off a specific misreading by naming it.
2. A question that opens a section the text then answers. A one-line reveal
   ("The result? A 40% drop.") is not this; state the point.
3. A note at the very start or end of the document about its scope or
   prerequisites. A sentence that opens a section by announcing how the
   section is split is not this.
4. The opening or closing of a hypothetical example.

Then the paragraph rules:

- Every paragraph adds something the reader did not have: a number, date,
  actor, source, mechanism, condition, limit, example, comparison, tradeoff,
  or decision.
- State each claim once. Cut a section summary that the section repeats, and a
  closing paragraph that restates the document. End with a decision, a limit,
  an open question, or a next step.
- Every question the text raises is answered in the text, removed, or listed
  as open at the end.
- Prose that hides a list ("First, … Second, …") becomes a list. A list whose
  items depend on one another becomes prose.

## 6. Structure by genre

These are orders, not required sections. Leave out a section the material
cannot fill and list it as a question in the reply; never write next steps the
writer did not give.

- **Report or status update**: the conclusion and any request first, then the
  evidence, then limits and next steps.
- **Analysis**: claim, evidence, reasoning, limits or counterargument,
  implication.
- **Recommendation**: decision criteria, options, tradeoffs, risks, the
  recommendation, and what would change it.
- **Summary**: main finding, supporting details, what was left out, what is
  uncertain.
- **Message or review comment**: the point or request in the first sentence,
  then the reason, then what you need from the reader.

## 7. Medium

- Use the target medium's syntax. When it is unknown, use plain text or simple
  Markdown.
- Use headings only for real sections, lists only for parallel items or
  steps, and tables only to compare items on the same attributes.
- Do not invent fields, labels, tags, or metadata the platform does not have.
- Bold a phrase or two per screen at most. No decorative emoji or separators.

## 8. Terms

- Use one term per concept for the whole text. Change the term only when the
  concept changes.
- Use the field's established term. Do not coin one by translating word for
  word; when no established term exists, describe the thing plainly or keep
  the original term.

## 9. Self-check

- [ ] Every claim is supported, narrowed, presented as judgment, or listed as
  missing evidence.
- [ ] No fact, number, source, name, quote, or link was invented.
- [ ] Every content change appears in the reply with its reason.
- [ ] The text states nothing that the reply lists as unknown.
- [ ] No sentence only describes the document, outside the four kinds in
  section 5.
- [ ] Every question the text raises is answered or listed as open.
- [ ] The ending adds a decision, limit, question, or next step from the
  material, or the text stops at its last claim.
