import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "unslop"
SKILL = PACKAGE / "skills" / "effective-writing"
REFERENCES = {"base-writing.md", "ko-writing.md", "en-writing.md", "tech-writing.md"}


def skill_text() -> str:
    return (SKILL / "SKILL.md").read_text(encoding="utf-8")


def frontmatter_value(text: str, key: str) -> str:
    frontmatter = text.split("---\n", 2)[1]
    match = re.search(rf"(?m)^{key}: (.+)$", frontmatter)
    assert match, f"frontmatter has no {key}"
    return match.group(1).strip()


class EffectiveWritingSkillPackageTests(unittest.TestCase):
    def test_package_shape_is_complete(self) -> None:
        expected = [
            PACKAGE / ".claude-plugin" / "plugin.json",
            PACKAGE / "commands" / "effective-writing.md",
            SKILL / "SKILL.md",
            SKILL / "agents" / "openai.yaml",
            SKILL / "evals" / "evals.json",
            SKILL / "scripts" / "lint_prose.py",
            *(SKILL / "references" / name for name in sorted(REFERENCES)),
        ]
        for path in expected:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())

    def test_reference_set_is_korean_english_and_technical_only(self) -> None:
        shipped = {path.name for path in (SKILL / "references").glob("*.md")}
        self.assertEqual(REFERENCES, shipped)

    def test_every_reference_is_linked_from_the_skill(self) -> None:
        linked = set(re.findall(r"\]\(references/([a-z-]+\.md)\)", skill_text()))
        self.assertEqual(REFERENCES, linked)

    def test_description_selects_and_disambiguates(self) -> None:
        description = frontmatter_value(skill_text(), "description")

        self.assertEqual("effective-writing", frontmatter_value(skill_text(), "name"))
        self.assertTrue(description.startswith("Use when"))
        self.assertLessEqual(len(description), 1024)
        self.assertNotIn(": ", description)
        self.assertNotIn(" #", description)
        for trigger in (
            "이 보고서 근거 없는 주장 걸러줘",
            "draft this report from these notes",
            "check this doc for unsupported claims",
            "/effective-writing",
            "$effective-writing",
            "Korean and English",
            "use unslop",
            "use gen-docs",
        ):
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, description)

    def test_hard_rules_forbid_invention_and_silent_content_edits(self) -> None:
        text = skill_text()
        for rule in (
            "Never invent a fact, number, date, name, quote, source, URL, or citation",
            "Every content change is reported",
            "A silent content edit is a defect",
            "Never translate",
            "Never overwrite a source file",
            "report.revised.md",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, text)

    def test_workflow_gates_run_in_order(self) -> None:
        text = " ".join(skill_text().split())
        gates = [
            "**Fix the frame.**",
            "Do not start drafting until the evidence boundary is fixed",
            "**List the claims.**",
            "Do not write the text until every `unsupported` claim is cut or flagged",
            "**Run the checker**",
            "Do not return the text while an `error` you could fix remains",
            "check by hand against `base-writing.md` section 9",
            "**Optional wording pass.**",
            "**Self-check**",
        ]
        positions = [text.find(gate) for gate in gates]
        for gate, position in zip(gates, positions):
            with self.subTest(gate=gate):
                self.assertGreaterEqual(position, 0)
        self.assertEqual(sorted(positions), positions)

    def test_unslop_pass_is_optional_and_rechecked(self) -> None:
        normalized = " ".join(skill_text().split())
        for phrase in (
            "If `unslop` is among the skills this runtime lists",
            "Do not install, fetch, or require it",
            "continue with the rules you have",
            "rerun step 5 and confirm that no claim from step 2 changed",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, normalized)

    def test_base_rules_carry_the_document_sentence_test_and_self_check(self) -> None:
        base = (SKILL / "references" / "base-writing.md").read_text(encoding="utf-8")
        for fragment in (
            "Evidence boundary",
            "only describe the document",
            "Four kinds may stay",
            "Never invent a URL",
            "## 9. Self-check",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, base)

    def test_language_files_leave_wording_to_unslop(self) -> None:
        for name in ("ko-writing.md", "en-writing.md"):
            text = (SKILL / "references" / name).read_text(encoding="utf-8")
            with self.subTest(reference=name):
                self.assertIn("base-writing.md", text)
                self.assertIn("unslop", text)

    def test_evals_cover_gates_refusal_and_sibling_routing(self) -> None:
        payload = json.loads((SKILL / "evals" / "evals.json").read_text(encoding="utf-8"))

        self.assertEqual("effective-writing", payload["skill_name"])
        self.assertGreaterEqual(len(payload["evals"]), 3)
        for item in payload["evals"]:
            with self.subTest(eval=item["id"]):
                self.assertGreaterEqual(len(item["assertions"]), 2)

        routing = payload["routing"]
        owners = {entry["expected_skill"] for entry in routing}
        self.assertTrue({"effective-writing", "unslop", "gen-docs"} <= owners)
        natural = [
            entry
            for entry in routing
            if entry["expected_skill"] == "effective-writing"
            and not entry["prompt"].startswith("$")
        ]
        self.assertTrue(natural, "routing needs a positive without a selector")

    def test_command_and_codex_descriptor_publish_the_selector(self) -> None:
        command = (PACKAGE / "commands" / "effective-writing.md").read_text(encoding="utf-8")
        openai = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        short = re.search(r'short_description: "([^"]+)"', openai)

        self.assertIn("Use the **effective-writing** skill", command)
        self.assertIn("$ARGUMENTS", command)
        self.assertIn("argument-hint:", command)
        self.assertIn("Never invent", command)
        self.assertIn('display_name: "Effective Writing"', openai)
        self.assertIn("$effective-writing", openai)
        self.assertIsNotNone(short)
        self.assertLessEqual(len(short.group(1)), 90)
        self.assertFalse(short.group(1).endswith("."))


if __name__ == "__main__":
    unittest.main()
