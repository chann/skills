#!/usr/bin/env python3
"""Check Korean and English Markdown prose for leftovers and padding.

Errors: chat-tool citation tokens, template placeholders, assistant chatter
that never belongs in a document. Warnings: tracking parameters,
document-describing signposts, unnamed authorities, dash and bold overuse, runs
of one-sentence paragraphs, emoji in headings, and closing offers that suit a
human message but often leak from a chat reply. Fenced code, inline code, and leading front matter are skipped.

Usage: lint_prose.py PATH [PATH ...]   (use - to read stdin)
Exit: 0 no errors, 1 at least one error, 2 usage or input error.
"""
import re
import sys
from pathlib import Path

I = re.I
EMOJI = (
    "[\U0001F000-\U0001FAFF\u2600-\u26FF\u2705\u2728\u274C\u274E"
    "\u2753-\u2757\u2764\u2B50\u2B55]"
)
KO_SIGNPOST_VERB = (
    r"(?:살펴(?:본다|봅니다|보겠습니다)|알아(?:본다|봅니다|보겠습니다)"
    r"|다룬다|다룹니다|다루겠습니다|설명한다|설명합니다|설명하겠습니다)"
)

# (id, name, severity, pattern). Patterns run over the code-masked text.
TEXT_RULES = [
    ("R1", "tool-residue", "error", re.compile(
        r"turn\d+(?:search|file|news|view|image)\d+|oaicite|oai_citation"
        r"|contentReference\[[^\]\n]*\]|citeturn|attributableIndex|grok_card"
        r"|\[web:\d+\]")),
    ("R2", "placeholder", "error", re.compile(
        r"(?i:\[(?:(?:Your|Insert|Describe|Link to|Paste)\b[^\]\n]{0,60}"
        r"|Enter\s[^\]\n]{1,60})\](?![(\[:])|\bLorem ipsum\b)"
        r"|\b(?:INSERT|PASTE)_[A-Z0-9_]+\b|\b[A-Z][A-Z0-9_]*_HERE\b"
        r"|\b(?:\d{4}|XXXX)-XX-XX\b"
        r"|\[(?:이름|회사명|링크 삽입|날짜 삽입|내용 삽입)\]|○{3,}")),
    ("R3", "assistant-chatter", "error", re.compile(
        r"^[ \t]*(?:Certainly|Of course|Great question)!"
        r"|^[ \t]*(?:물론입니다|좋은 질문입니다)[!.]"
        r"|\bAs of my last knowledge update\b"
        r"|\bAs an AI(?: language model| assistant|,)", I | re.M)),
    ("R4", "tracking-param", "warn", re.compile(
        r"https?://[^\s)>\]]*[?&](?:utm_\w+|fbclid|gclid|mc_cid|mc_eid)=", I)),
    ("R5", "signpost", "warn", re.compile(
        r"\bIn this (?:section|article|post|document|guide),?\s+(?:we|I)"
        r"(?:'ll|\s+will)\b"
        r"|\bAs (?:mentioned|noted|discussed)\s+(?:above|earlier)\b"
        r"|\bLet'?s\s+(?:dive|delve|break\s+(?:this|it)\s+down|unpack)\b"
        r"|\bIn conclusion\b|\bTo sum up\b"
        r"|[이본]\s*(?:글|절|장|문서|섹션)에서는[^.\n]{0,60}" + KO_SIGNPOST_VERB
        + r"|앞서\s*(?:살펴본|말한|언급한|설명한)\s*(?:것처럼|바와\s*같이|대로)"
        r"|정리하자면|요약하자면|결론적으로", I)),
    ("R6", "vague-authority", "warn", re.compile(
        r"\b(?:experts|researchers|studies|analysts|critics|observers"
        r"|many|some)\s+(?:say|show|suggest|believe|argue|agree)\b"
        r"|\bit is widely (?:believed|known|recognized|accepted)\b"
        r"|\bindustry reports suggest\b"
        r"|전문가들(?:은|에\s*따르면)|업계에서는"
        r"|많은\s*개발자(?:들)?(?:이|가|은|는)\s"
        r"|일반적으로 알려진|[라다]고\s*알려져\s*있", I)),
    ("R11", "closing-offer", "warn", re.compile(
        r"^[ \t]*(?:Sure|Absolutely)!"
        r"|\bI hope this helps\b|\bLet me know if you\b"
        r"|\bFeel free to reach out\b"
        r"|도움이 (?:되었으면|됐으면|되길) (?:좋겠습니다|바랍니다)"
        r"|궁금한 점이 있으(?:시)?면 언제든", I | re.M)),
]

HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.*)$")
KINDS = [
    ("heading", HEADING),
    ("list", re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")),
    ("table", re.compile(r"^\s*\|")),
    ("quote", re.compile(r"^\s*>")),
    ("hr", re.compile(r"^\s*(?:[-*_]\s*){3,}$")),
    ("html", re.compile(r"^\s*<|^ {4,}\S")),
]
FENCE = re.compile(r"^(?:[ \t]*>)*[ \t]*(`{3,}|~{3,})")
# An inline span may wrap onto the next line but never crosses a blank line.
INLINE_CODE = re.compile(r"(`+)(?!`)((?:(?!\n[ \t>]*\n)[^`]|`(?!\1))+?)\1(?!`)")
FRONT_MATTER_LINE = re.compile(r"^(?:[\w-]+:(?:\s|$)|[ \t]|- |$)")
SENTENCE_END = re.compile(r"[.!?。…]['\"”’)\]*]*$")
BOLD = re.compile(r"\*\*[^*\n]+?\*\*")


def front_matter_end(lines):
    """Return the line count of a leading YAML front matter block, or 0."""
    if not lines or lines[0].strip() != "---":
        return 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return i + 1
        if not FRONT_MATTER_LINE.match(lines[i]):
            return 0
    return 0


def opens_fence(line):
    m = FENCE.match(line)
    if not m or (m.group(1)[0] == "`" and "`" in line[m.end():]):
        return None
    return m.group(1)


def mask_code(text):
    """Return (lines, masked lines): code and front matter blanked, count kept."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out = list(lines)
    start = front_matter_end(lines)
    fence = None
    for i, line in enumerate(lines):
        if i < start:
            out[i] = ""
            continue
        m = FENCE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            out[i] = ""
        elif opens_fence(line):
            fence = opens_fence(line)
            out[i] = ""
    joined = INLINE_CODE.sub(
        lambda c: re.sub(r"[^\n]", " ", c.group(0)), "\n".join(out)
    )
    return lines, joined.split("\n")


def line_kind(line):
    for kind, pattern in KINDS:
        if pattern.match(line):
            return kind
    return "prose"


def blocks(lines):
    """Yield (kind, first_line_number, [lines]) for each Markdown block."""
    cur = None
    for n, line in enumerate(lines, 1):
        if not line.strip():
            cur = None
            continue
        kind = line_kind(line)
        lazy = cur and cur[0] in ("list", "quote") and kind == "prose"
        if cur is None or (kind != cur[0] and not lazy) or kind == "heading":
            cur = (kind, n, [])
            yield cur
        cur[2].append(line)


def excerpt(text, limit=72):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def check_dash_density(block):
    return " ".join(block[2]).count("—") >= 2


def check_bold_density(block):
    return len(BOLD.findall(" ".join(block[2]))) >= 3


def check_emoji_heading(block):
    return block[0] == "heading" and re.search(EMOJI, block[2][0]) is not None


def is_punch(block):
    text = " ".join(" ".join(block[2]).split())
    if len(text) > 80 or not SENTENCE_END.search(text):
        return False
    return len(re.findall(r"[.!?。…](?=\s|$)", text)) <= 1


def punch_paragraph_lines(all_blocks):
    found, run = [], []
    for block in all_blocks + [("end", 0, [])]:
        if block[0] == "prose" and is_punch(block):
            run.append(block)
            continue
        if len(run) >= 3:
            found.append(run[0][1])
        run = []
    return found


BLOCK_RULES = [
    ("R7", "dash-density", check_dash_density, ("prose",)),
    ("R8", "bold-density", check_bold_density, ("prose",)),
    ("R10", "emoji-heading", check_emoji_heading, ("heading",)),
]
BLOCK_SEVERITY = "warn"


def lint(text):
    """Return sorted findings as (line, severity, rule_id, name, excerpt)."""
    source, lines = mask_code(text)
    masked = "\n".join(lines)
    found = []
    for rid, name, severity, pattern in TEXT_RULES:
        for m in pattern.finditer(masked):
            line = masked.count("\n", 0, m.start()) + 1
            found.append((line, severity, rid, name, excerpt(m.group(0))))
    all_blocks = list(blocks(lines))
    for rid, name, check, kinds in BLOCK_RULES:
        for block in all_blocks:
            if block[0] in kinds and check(block):
                ex = excerpt(source[block[1] - 1])
                found.append((block[1], BLOCK_SEVERITY, rid, name, ex))
    for line in punch_paragraph_lines(all_blocks):
        ex = excerpt(source[line - 1])
        found.append((line, BLOCK_SEVERITY, "R9", "punch-paragraphs", ex))
    return sorted(found, key=lambda f: (f[0], int(f[2][1:])))


def read_source(arg):
    """Return the decoded text of a path or stdin, or raise ValueError."""
    if arg == "-":
        data = sys.stdin.buffer.read()
    else:
        path = Path(arg)
        if not path.exists():
            raise ValueError(f"{arg}: no such file")
        if not path.is_file():
            raise ValueError(f"{arg}: not a regular file")
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise ValueError(f"{arg}: {exc.strerror}") from exc
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"{arg}: not valid UTF-8") from None


def main(argv):
    args = argv[1:]
    if not args or any(a.startswith("-") and a != "-" for a in args):
        print("usage: lint_prose.py PATH [PATH ...]  (- reads stdin)",
              file=sys.stderr)
        return 2
    try:
        sources = [(a, read_source(a)) for a in args]
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    errors = warnings = 0
    for arg, text in sources:
        for line, severity, rid, name, ex in lint(text):
            print(f"{arg}:{line}: {severity} {rid} {name}: {ex}")
            if severity == "error":
                errors += 1
            else:
                warnings += 1
    print(f"{errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
