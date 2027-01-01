# Screen parts

Class names refer to `assets/dashboard.css`. In a project with its own
components, use those and keep the choices described here.

## Layout

Pick the layout from what the reader does, not from what data is available.

| The reader asks | Layout |
|---|---|
| Is anything wrong? | Problems first, with what is affected and since when. Healthy items fold into one count. |
| Are we on track? | One lead metric with its target and trend, two to four supporting metrics, then a breakdown. |
| What do I do next? | The table or board fills the screen. Metrics shrink to a line of counts above it. |
| Why did it change? | Filters, one large chart, and the rows behind it. |
| How is this set up? | One column of labelled groups, at most 720 px wide, with the save action beside what it saves. |

When two fit, use the one the reader opens the screen for and put the other
below it.

More than five metrics at the top means the question is not settled. Return to
the content list.

## Navigation and page head

- The current page gets a background and heavier text, and `aria-current="page"`.
- A count in the navigation is a plain number. Use a status tone only when it
  needs action.
- Below 880 px the navigation becomes one scrolling row. Hiding it behind a menu
  is fine only when the project already has that menu.
- The head holds the page title, the period or filter in effect, and the
  actions. Show when the data was last updated, with a time zone if readers are
  in several. Use the source's own time when it has one, otherwise the time it
  was read, and say which.

## Metric

```html
<section class="dash-metric lead">
  <h2 class="label">이번 주 주문</h2>
  <p class="value">1,284<span class="unit">건</span></p>
  <p class="note"><span class="dash-change" data-tone="good">▲ 6.4%</span> 지난주 같은 기간 대비</p>
  <div class="dash-bars" role="img" aria-label="일별 주문, 12월 27일부터 1월 2일까지. 최고는 12월 29일 241건">
    <i style="--v:.71"></i><i style="--v:.84"></i><i style="--v:1" data-on></i>…
  </div>
</section>
```

- Put the unit and the period in words. "1,284" alone is not a metric.
- The arrow shows direction and the tone shows whether that is good. A falling
  cost is `▼` with `data-tone="good"`. Leave the tone out when neither direction
  is better.
- Compare equal spans. Three days of this week against all of last week is a
  false drop.
- No baseline in the source means no change line.
- Round for reading and keep the exact value where someone needs it, such as the
  table below or a `title`.

## Table

Use a table when people compare rows or look one up.

- Put the identifying column first as `<th scope="row">`, and the status near it.
- Numbers go in `.number` cells, with the unit in the header instead of every
  row.
- An empty value is a dash with a reason the reader can find, never 0.
- Wrap it in `<div class="dash-scroll" role="region" aria-label="…" tabindex="0">`
  so it scrolls from the keyboard.
- Sort by what needs attention and say so in the table's heading. `aria-sort`
  belongs on a column that readers can sort.
- Say how many rows exist when only some are shown. When the total is unknown,
  say that in the reply.

## Status

| Tone | Means | Typical words |
|---|---|---|
| `good` | Finished or healthy | 완료, Delivered, Healthy |
| `warn` | Needs attention soon | 승인 대기, Expiring, Degraded |
| `bad` | Failed or late, act now | 실패, Overdue, Down |
| none | Moving normally or not started | 진행 중, Draft, Scheduled |

Use the product's own words and give each word one tone everywhere. When most
rows would be `good`, leave them without a tone so the exceptions stand out.

## Board item

Show what identifies the item, its status, the one value people scan for, and
the next date or owner, in that order. Keep an id when people search by it, in
muted text. Move anything else to the detail view and name it in the reply.

```html
<article class="dash-item">
  <div class="row"><span class="title">온누리상사</span><span class="dash-status" data-tone="bad">배송 지연</span></div>
  <p>12박스</p>
  <div class="row meta"><span>1월 6일 출고 예정</span><span>SHP-2041</span></div>
</article>
```

## Charts

Use the project's chart library when it has one. Otherwise `.dash-bars` and
`.dash-meter` cover short series and progress, and an inline SVG covers a line.
`.dash-bars` shows only the shape. Put `.dash-bar-labels` below it with one child
per bar for dates or values, and use a table when the labels do not fit.

| The chart answers | Form |
|---|---|
| How did it change over many points? | Line |
| How did it change over a few periods? | Vertical bars |
| Which is bigger? | Horizontal bars, sorted by value |
| How is the whole divided? | One stacked bar, at most five parts, the rest as "other" |
| How far along is it? | Meter with the value and the target as text |
| Do two measures move together? | Scatter plot |
| What is the exact figure? | A table, not a chart |

- Bars start at zero. A line may start elsewhere when its axis says so.
- One vertical axis per chart. Two units mean two charts.
- Label lines at their end instead of using a legend when there is room.
- A period that is not over yet looks different from a finished one and says so.
  When the source does not tell you, ask in the reply instead of marking it.
- Gaps in the data stay gaps. Do not draw a line through them.
- Give the chart a text alternative that states the fact, and the values as a
  table when people need them.

## Settings and forms

Every input has a visible label above it (a search box in the page head may use
`aria-label`), help text below it, and an error that
says how to fix the value. Group fields by what they change. Separate
destructive actions from the rest and confirm them by naming what is lost.

## States

| State | What the region shows |
|---|---|
| Loading | Its own shape with `.dash-loading`, the same height as the result, so nothing jumps |
| Empty | Why it is empty and the action that fills it. "No results for this filter" differs from "nothing yet". |
| Error | What failed, whether the rest can be trusted, and a retry. Other regions stay up. |
| Partial | The values that arrived and the names of the sources that did not |
| Stale | The last good values with the time they were read, in `.dash-notice` |
| No access | What permission is missing and who grants it |

## Korean text

- Korean needs a font with Hangul. The stylesheet uses Pretendard when the
  reader has it and the system font otherwise.
- Uppercase and wide letter spacing do nothing for Hangul. Use weight and color
  to quiet a label.
- Write units the way readers say them: 1,284건, 3,892만 원, 2시간 전. Keep one
  rounding unit within a table.
