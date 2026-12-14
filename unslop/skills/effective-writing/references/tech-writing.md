# Technical writing rules

Apply to design docs, PR descriptions, incident reports, READMEs, runbooks, API
docs, and code review comments, together with `base-writing.md` and the
language file. Examples are in English; the rules hold in Korean too.

## 1. Argument

- Give each paragraph one step of the argument, and say in its first sentence
  which step. Split a paragraph that mixes investigation, result, and
  evaluation.
- Introduce a concept by what it does, or by how it differs from something the
  reader knows, before you define it.
- Answer objections before the conclusion, then state the conclusion once. Do
  not conclude, rebut, and conclude again.
- When you write "not A but B", give the reason A is wrong in one sentence.
- A causal claim states its mechanism: how the cause produced the effect. When
  the mechanism is unknown, say that the link was observed but not explained.
- Order alone does not show a link. When the material shows only that A came
  before B, state the order with the recorded events and say the link is
  unconfirmed ("14:02에 배포했고 14:05에 503 알림이 났지만, 배포가 원인인지는
  확인하지 못했다"). Do not write "how A caused B is unknown", which takes the
  link as given, and do not call a recorded event the onset of the failure
  unless the source gives the onset.
- Do not reduce an outcome with several causes to one cause. Do not call two
  different decisions, causes, or bugs "the same".
- Replace "always", "never", "guarantees", and "detects every" with the
  condition under which the statement holds ("while the lock is held", "for
  inputs under 1 MB").
- Check that the examples cover the whole claim. When they cover only part,
  narrow the claim to that part.
- Put a forward reference ("covered below") at the end of a finished argument,
  and make sure the later section covers it.
- After "however" or "but", move the argument forward. Do not end a section on
  a concession.

## 2. Reader load

- Keep an identifier (file, function, flag, error code, timestamp) when the
  reader will run, search, or cite it. Drop one that appears once and does
  nothing for the reader.
- When a phrase could point to two things, name the one you mean.
- Before a second example, say what it shows that the first did not.
- Explain the term a section depends on before the section leans on it.

## 3. Verification

- Say what was run and what it showed: the command, the environment, the
  result. Write "not tested on X" for what was not covered.
- Do not write "works", "fixed", "verified", or "no regressions" without that
  record. In a PR description, describe the change itself ("waits for the
  upload to finish before asserting"). When the notes say "fixed" with no
  run, state the fix without claiming a run ("Fixes the flaky
  `test_upload_timeout`; no CI run is attached yet") and list the missing run
  in the reply.
- Copy commands, paths, and output from the source instead of retyping them.
  Put code, logs, and configuration in code blocks.

## 4. Headings

- A heading names the question its section answers or the thing it covers.
- Avoid headings that narrate the writing ("Back to the example"), headings
  that give away a punchline, and headings that join two topics with a dash.

## 5. Genres

- **Design doc**: problem, constraints, options with tradeoffs, decision, how
  it will be verified, open questions.
- **PR description**: what changes for users or callers, why, how it was
  verified, risks, and what was not tested.
- **Incident report**: impact (who, how long, how much), timeline, cause with
  its mechanism, fix, follow-ups with owners. A timeline entry records when
  something was observed or alerted, not when it began: write "confirmed at
  14:21", and do not reason from the gap between two observation times unless
  the source gives the onset times. A follow-up the writer stated is the
  writer's decision: keep it and ask for its owner, scope, and date in the
  reply; do not invent them, and do not cut it for lacking them.
- **README or how-to**: the task, prerequisites, steps, the expected result,
  and what to do when it fails.
- **Code review comment**: the problem, where it is, why it matters, a
  concrete suggestion, and whether it blocks the merge.

## 6. Honesty

- When an example may look contrived, say why the situation is realistic,
  using facts the reader can check.
- Never imply that something was checked when it was not.
