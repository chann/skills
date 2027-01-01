---
name: dashboard-design
description: Use when a screen that puts several metrics, charts, tables, or statuses together is about to be built, redesigned, or specified, even if nobody calls it a dashboard, including "대시보드 만들어줘", "관리자 페이지 만들어줘", "매출이랑 주문 현황을 한 화면에서 보고 싶어", "이 대시보드 AI가 만든 티 안 나게 고쳐줘", "build an admin panel", "make a monitoring page", "clean up this dashboard", "/dashboard-design", or "$dashboard-design". Builds the screen in the project's own stack from a content list that ties every value to a real source, then checks it for lost or invented values, contrast, and narrow widths. Carries light and dark design tokens for projects without a design system. For design rules taken from a reference image use extract-taste, for a page of buttons that wake a bot use make-bot-ui, and for the wording of prose use unslop.
---

# Dashboard Design

Build a screen where the reader finds the answer first and can trust every
value on it. Two things ruin a dashboard: numbers that came from nowhere, and a
layout where everything is equally loud. Step 1 prevents the first. The build
order in step 3 prevents the second.

Every file named below sits next to this one; resolve it from this file's
absolute path.

## 1. List the content before any markup

Write the list down and keep it until step 4. Start with who opens the screen
and the one question or decision it serves. When nobody told you, infer it, and
say in the reply that you did.

**An existing screen.** Save its rendered HTML as the before file, outside what
ships. For a screen that JavaScript builds, save
`document.documentElement.outerHTML` from a browser, not the source. List every
label, value with its unit and period, status, date, name, navigation item,
action, chart series, form field, link, and test id. Mark values that disagree,
such as a count in the navigation and the same count in a card. From a
screenshot, copy what is legible and mark the rest as unreadable. Do not guess
it.

**A new screen.** List each metric with its source (a table, query, endpoint,
or file), unit, period, and what it is compared with, then each action the
reader takes from here.

Look for the sources in the repository before asking. A metric without a source
stays off the screen even when the user asked for it by name, and the reply says
what is missing. Only when the project has no data at all, keep a small sample
set in one clearly named file and show a visible "sample data" label on the
screen.

Go on when every planned element points to a line of this list.

## 2. Decide where the look comes from

Use the first one that exists:

1. what the user asked for, including a `taste/` canvas they point to;
2. the product's design system, theme, or component library;
3. the product's brand color, as `--accent` in `assets/dashboard.css`;
4. `assets/dashboard.css` as it is.

Styles written for this one page are not a design system, and the color of its
gradient is not a brand color. Either one counts when other pages or the
product's documents use it too.

With 1 or 2, keep that look and take only the content, order, and checks from
this skill. With 3 or 4, copy the stylesheet into the project. A standalone HTML
file gets the rules it uses in its own `<style>`. A project that styles through
Tailwind or a component library gets the tokens in its theme first. Do not add a
font, icon set, or chart library for this.

For an existing screen, name what is wrong before changing it, each with the
place it shows:

| What you see | What to do |
|---|---|
| A row of equal cards, whatever they say | Order them by the question and give the lead metric more room |
| Gaps that follow no scale | Snap them to the scale in step 3 |
| Border, shadow, and fill on the same box | Keep one |
| A value barely larger than its label | Enlarge the value, quiet the label |
| Gradients, or loud color on things that are fine | Keep color for the action and for status |
| Emoji as icons, or one icon used for three things | Use the project's icon set, or only the label |
| A greeting, or a subtitle that repeats the title | Show the page title and the period it covers |
| Several buttons styled as the main one | Pick one, make the rest quiet |
| A chart nobody can read a fact from | State the question it answers, or replace it with the number |
| The same fact in two places | Keep the one closer to where it is used |

## 3. Build in this order

Finish each layer before the next, because a later layer cannot repair an
earlier one. Read `references/screen-parts.md` before writing the parts. It
holds the layouts, sizes, markup, chart choices, and states.

1. **Order.** The answer to the question comes first, then what explains it,
   then the detail to act on. One idea per card.
2. **Space.** Use only 4, 8, 12, 16, 24, and 32 px. Related things sit closer
   than unrelated ones. Cards, headings, and tables share one left edge.
3. **Type.** Still without color. The key value is the largest text on the
   screen, at least twice the size of its label, and the page title stays
   modest. Every number has its unit, and columns of numbers use tabular figures
   and align right. Stop and look at it with `filter: grayscale(1)` on the
   root element: if you cannot tell what comes first, go back to order.
4. **Color.** One accent, for the main action and the current selection. Status
   tones only for a status or a change that is good or bad, always with the word
   or the arrow. Everything else stays neutral, and a thin line or a background
   step separates surfaces.
5. **Charts.** Only where the shape of the data answers something the number
   does not. Draw real series, highlight one thing, and name the period.
6. **States.** Every region that loads data gets loading, empty, and error, plus
   stale for a failed refresh or data older than its usual interval. A source
   that failed never shows as 0. A page with fixed content needs none of these.

Keep what the screen does: handlers, routes, field names, permissions, and test
ids survive a redesign.

## 4. Check the result

1. **Values.** For an existing screen, save the rendered result as the after
   file and run:

   ```bash
   python3 scripts/compare_content.py before.html after.html
   ```

   Fix each lost line, or name it in the reply. An added number needs a source.
   An added label, unit, or text alternative is fine. The script cannot tell
   which label a number belongs to or which way a change points, so read each
   label and value pair against the list yourself. For a new screen, recompute
   each key metric from its source and compare.
2. **Widths and themes.** Render it at 360, 768, and 1440 px in every theme the
   product has. Nothing is clipped or overlaps, the page does not scroll
   sideways, and navigation stays reachable. Wide tables and boards scroll
   inside their own container.
3. **Hard content.** Try a very long name, a very large number, and zero rows.
   Made-up values are fine for this, as long as you take them out again.
4. **Access.** Text has 4.5:1 contrast. Input borders, focus rings, and chart
   marks that carry meaning have 3:1. A button is identified by its text, so its
   border is exempt. The colors in `assets/dashboard.css` already meet this in
   both themes, so measure only the ones you changed or added. Every action works
   from the keyboard with a visible focus.
5. **Emphasis.** At most one main action. A screen that is only read has none.

Without a browser, report checks 2 to 4 as `INCONCLUSIVE`, never as passed.

## Refusals

- Do not invent a metric, trend, comparison, person, or status to fill a space.
  Remove the space.
- Do not correct the user's data silently. Keep it and report what looks wrong.
- Do not drop a value or an action without naming it in the reply.
- Do not replace the product's framework, component library, or design system.

## Integration

**Pairs with:** `extract-taste` when the look should come from a reference, and
`arena` when the user wants several designs to choose from.

**Reply:** where the screen is and the question it answers, where each key value comes from (or that it was carried over from the old screen unverified), what changed and why in three to five lines for a redesign, everything removed or left out, anything in the data that looks wrong, and each check with its result.
