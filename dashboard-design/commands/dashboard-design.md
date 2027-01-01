---
description: Build or redesign a screen of metrics, charts, tables, and statuses without losing or inventing a value.
argument-hint: "[request, file, or screenshot]"
---

Use the **dashboard-design** skill for this screen.

Input:
- Use `$ARGUMENTS` and any attached file or screenshot when present.
- Otherwise use the screen already under discussion. With none, ask which
  question the screen should answer.

List the content before any markup, and tie each metric to a source in the
project. A metric without a source stays off the screen. Keep the product's own
design system when it has one. Work in order: order, space, type, color, charts,
states. For an existing screen, compare the HTML before and after with the
packaged script and explain every line it prints. Report a check you could not
run as `INCONCLUSIVE`.
