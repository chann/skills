import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "extract-taste" / "skills" / "extract-taste"


def test_korean_style_extraction_is_available_without_a_selector():
    frontmatter = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[1]
    description = next(line for line in frontmatter.splitlines() if line.startswith("description: "))
    evals = json.loads((SKILL / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
    phrases = [phrase for phrase in re.findall(r'"([^"]+)"', description) if re.search(r"[가-힣]", phrase)]

    assert description.startswith("description: Use when ")
    assert "disable-model-invocation" not in frontmatter
    assert any(
        not re.search(r"[/$]extract-taste\b", case["prompt"])
        and any(phrase in case["prompt"] for phrase in phrases)
        for case in evals
    )


def test_canvas_template_stays_portable():
    instructions = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    template_path = "templates/canvas.html"
    canvas = (SKILL / template_path).read_text(encoding="utf-8")

    assert template_path in instructions
    assert not re.search(r"\b(?:src|srcset|href)\s*=|\burl\s*\(|@import\b", canvas, re.I)
