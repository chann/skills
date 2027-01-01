#!/usr/bin/env python3
"""List what a redesigned screen lost or added, from two saved HTML files.

Usage: compare_content.py BEFORE AFTER

Save each file after the page has rendered, for example with
document.documentElement.outerHTML. Words are compared by presence, and numbers
by how often they appear. It does not see which label a number belongs to or
which way a change points.

Exit status: 0 no difference, 1 differences to fix or explain, 2 unusable input.
"""

import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

SKIPPED = {"script", "style", "template", "noscript"}
SPOKEN = ("aria-label", "alt", "placeholder", "title")
HOOKS = ("href", "action", "name", "data-testid", "data-test", "data-cy")
NUMBER = re.compile(r"\d+(?:\.\d+)*")
WORD = re.compile(r"[^\W\d_]+")
THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")


class Screen(HTMLParser):
    def __init__(self, html: str) -> None:
        super().__init__()
        self.texts: list[str] = []
        self.hooks: set[str] = set()
        self._skipping = 0
        self.feed(html)
        self.close()
        joined = " ".join(self.texts)
        self.numbers = Counter(NUMBER.findall(joined))
        self.words = set(WORD.findall(joined.casefold()))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in SKIPPED:
            self._skipping += 1
        if self._skipping:
            return
        values = {key: value for key, value in attrs if value}
        spoken = [values[key] for key in SPOKEN if key in values]
        if tag == "input" and values.get("type") not in {"hidden", "password"}:
            spoken.append(values.get("value", ""))
        for text in spoken:
            self.handle_data(text)
        if tag not in {"link", "meta"}:
            self.hooks.update(f"{key}={values[key]}" for key in HOOKS if key in values)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in SKIPPED:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIPPED and self._skipping:
            self._skipping -= 1

    def handle_data(self, data: str) -> None:
        text = THOUSANDS.sub("", " ".join(data.split()))
        if text and not self._skipping:
            self.texts.append(text)


def unmatched(source: Screen, other: Screen, verb: str) -> list[str]:
    """Describe what `source` has and `other` does not."""
    lines = []
    for text in dict.fromkeys(source.texts):
        words = [word for word in WORD.findall(text.casefold()) if word not in other.words]
        if words:
            lines.append(f'{verb} text: "{text}" ({", ".join(dict.fromkeys(words))})')
    for number, count in (source.numbers - other.numbers).items():
        seen = source.numbers[number]
        lines.append(f"{verb} number: {number}" + (f" ({count} of {seen})" if seen > 1 else ""))
    lines += [f"{verb} hook: {hook}" for hook in sorted(source.hooks - other.hooks)]
    return lines


def main(arguments: list[str]) -> int:
    if len(arguments) != 2:
        print("usage: compare_content.py BEFORE AFTER", file=sys.stderr)
        return 2
    screens = []
    for name in arguments:
        try:
            screen = Screen(Path(name).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            return 2
        if not screen.texts:
            print(f"{name}: no visible text; save the HTML after the page has rendered", file=sys.stderr)
            return 2
        screens.append(screen)

    before, after = screens
    lines = unmatched(before, after, "lost") + unmatched(after, before, "added")
    print("\n".join(lines) or "No difference in words, numbers, or hooks.")
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
