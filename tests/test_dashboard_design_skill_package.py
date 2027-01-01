import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "dashboard-design"
SKILL = PACKAGE / "skills" / "dashboard-design"
SCRIPT = SKILL / "scripts" / "compare_content.py"
STYLES = SKILL / "assets" / "dashboard.css"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class DashboardDesignSkillPackageTests(unittest.TestCase):
    def test_plugin_shape_is_complete(self) -> None:
        expected = (
            PACKAGE / ".claude-plugin" / "plugin.json",
            PACKAGE / "README.md",
            PACKAGE / "README.ko.md",
            PACKAGE / "commands" / "dashboard-design.md",
            SKILL / "SKILL.md",
            SKILL / "agents" / "openai.yaml",
            SKILL / "evals" / "evals.json",
            SKILL / "references" / "screen-parts.md",
            STYLES,
            SCRIPT,
        )
        for path in expected:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())
        self.assertTrue(os.access(SCRIPT, os.X_OK))

    def test_plugin_metadata(self) -> None:
        metadata = json.loads(read(PACKAGE / ".claude-plugin" / "plugin.json"))
        self.assertEqual("dashboard-design", metadata["name"])
        self.assertEqual("0.1.0", metadata["version"])

    def test_it_starts_from_natural_requests_and_both_selectors(self) -> None:
        front = read(SKILL / "SKILL.md").split("---\n", 2)[1]
        self.assertIn("name: dashboard-design\n", front)
        self.assertIn("description: Use when", front)
        self.assertNotIn("disable-model-invocation", front)
        self.assertIn("even if nobody calls it a dashboard", front)
        for selector in ("/dashboard-design", "$dashboard-design"):
            self.assertIn(selector, front)
        self.assertIn("$dashboard-design", read(SKILL / "agents" / "openai.yaml"))
        command = read(PACKAGE / "commands" / "dashboard-design.md")
        self.assertIn("Use the **dashboard-design** skill", command)
        self.assertIn("$ARGUMENTS", command)

    def test_every_file_the_skill_names_ships_with_it(self) -> None:
        text = read(SKILL / "SKILL.md") + read(SKILL / "references" / "screen-parts.md")
        named = set(re.findall(r"\b(?:assets|references|scripts)/[\w.-]+\.\w+", text))
        self.assertEqual(3, len(named))
        for name in named:
            with self.subTest(file=name):
                self.assertTrue((SKILL / name).is_file())

    def test_readmes_document_exact_installs_and_selectors(self) -> None:
        for path in (PACKAGE / "README.md", PACKAGE / "README.ko.md"):
            with self.subTest(path=path.relative_to(ROOT)):
                text = read(path)
                self.assertEqual(2, text.count("chann/skills --skill dashboard-design"))
                self.assertIn("/dashboard-design", text)
                self.assertIn("$dashboard-design", text)
                self.assertIn("scripts/compare_content.py", text)

    def test_evals_route_korean_requests_to_the_right_owner(self) -> None:
        routing = json.loads(read(SKILL / "evals" / "evals.json"))["routing"]
        owners = {route["expected_skill"] for route in routing}
        self.assertEqual({"dashboard-design", "extract-taste", "make-bot-ui", "unslop", None}, owners)
        unnamed = [
            route
            for route in routing
            if route["expected_skill"] == "dashboard-design" and "대시보드" not in route["prompt"]
        ]
        self.assertGreaterEqual(len(unnamed), 2)


class StylesheetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.css = read(STYLES)
        self.colors = {
            name: (light, dark)
            for name, light, dark in re.findall(
                r"--([\w-]+): light-dark\((#[0-9a-f]{6}), (#[0-9a-f]{6})\);", self.css
            )
        }

    @staticmethod
    def contrast(first: str, second: str) -> float:
        def luminance(color: str) -> float:
            channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
            linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        high, low = sorted((luminance(first), luminance(second)), reverse=True)
        return (high + 0.05) / (low + 0.05)

    def test_text_and_marks_are_readable_in_both_themes(self) -> None:
        pairs = [
            (text, back, 4.5)
            for text in ("text", "text-muted")
            for back in ("surface", "sunken", "hover")
        ]
        pairs += [(tone, "surface", 4.5) for tone in ("good", "warn", "bad", "idle")]
        pairs += [(tone, f"{tone}-soft", 4.5) for tone in ("good", "warn", "bad", "idle")]
        pairs += [("on-accent", "accent", 4.5)]
        pairs += [(mark, back, 3.0) for mark in ("accent", "line-control") for back in ("surface", "sunken")]
        pairs += [("accent", "hover", 3.0)]
        for front, back, minimum in pairs:
            for theme, name in enumerate(("light", "dark")):
                with self.subTest(front=front, back=back, theme=name):
                    ratio = self.contrast(self.colors[front][theme], self.colors[back][theme])
                    self.assertGreaterEqual(ratio, minimum)

    def test_spacing_comes_from_the_scale(self) -> None:
        declared = re.findall(r"(?<![\w-])((?:padding|margin|gap)[\w-]*): ([^;]+);", self.css)
        self.assertGreater(len(declared), 30)
        for name, value in declared:
            raw = set(re.findall(r"\d+px", value)) - {"2px"}
            with self.subTest(declaration=f"{name}: {value}"):
                self.assertEqual(set(), raw)

    def test_no_grid_can_be_widened_by_its_content(self) -> None:
        # A grid track is as wide as its longest unbroken content unless its minimum is set.
        grids = re.findall(r"^ *([^\n{]+) \{ ([^}]*display: grid;[^}]*)\}", self.css, re.M)
        self.assertGreater(len(grids), 5)
        for selector, rule in grids:
            with self.subTest(selector=selector):
                self.assertIn("minmax(", rule)

    def test_every_token_in_use_is_defined(self) -> None:
        defined = set(re.findall(r"(--[\w-]+):", self.css))
        # --v and --tone are set by the markup.
        self.assertEqual(set(), set(re.findall(r"var\((--[\w-]+)", self.css)) - defined - {"--v", "--tone"})

    def test_classes_in_the_reference_exist(self) -> None:
        used = set(re.findall(r"dash-[a-z]+", read(SKILL / "references" / "screen-parts.md")))
        self.assertGreater(len(used), 8)
        self.assertEqual(set(), {name for name in used if f".{name}" not in self.css})


class CompareContentTests(unittest.TestCase):
    BEFORE = """<title>Shop</title><nav><a href="/orders">Orders (3)</a></nav>
        <h2>Revenue</h2><p>$38,920</p><p>-2.1% vs last month</p>
        <input name="q" placeholder="Search orders"><button data-testid="export">Export</button>"""

    def compare(self, before: str, after: str, code: int) -> str:
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for name, html in (("before.html", before), ("after.html", after)):
                path = Path(folder) / name
                path.write_text(html, encoding="utf-8")
                paths.append(str(path))
            result = subprocess.run(
                [sys.executable, str(SCRIPT), *paths], capture_output=True, text=True
            )
        self.assertEqual(code, result.returncode, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_new_markup_with_the_same_content_passes(self) -> None:
        after = """<title>Shop</title><link href="app.css"><meta name="viewport"><style>.a{width:99px}</style>
            <label>Search orders<input name="q"></label><button data-testid="export">Export</button>
            <section><h2>Revenue</h2><b>$</b><b>38920</b><p>▼ 2.1% <small>vs last month</small></p></section>
            <a href="/orders">Orders <span>3</span></a><script>var total = 41;</script>"""
        self.assertIn("No difference", self.compare(self.BEFORE, after, 0))

    def test_lost_and_invented_content_is_listed(self) -> None:
        after = self.BEFORE.replace("$38,920", "$39,000").replace(' data-testid="export"', "")
        after += "<p>Up 14% on forecast</p>"
        output = self.compare(self.BEFORE, after, 1)
        for line in (
            "lost number: 38920",
            "added number: 39000",
            "lost hook: data-testid=export",
            "added number: 14",
            'added text: "Up 14% on forecast" (up, on, forecast)',
        ):
            with self.subTest(line=line):
                self.assertIn(line, output)

    def test_a_repeated_number_that_disappears_once_is_listed(self) -> None:
        output = self.compare("<p>Late 3</p><p>Open 3</p>", "<p>Late 3</p><p>Open 1</p>", 1)
        self.assertIn("lost number: 3 (1 of 2)", output)
        self.assertIn("added number: 1", output)

    def test_a_page_saved_before_it_rendered_is_refused(self) -> None:
        shell = '<div id="root"></div><script src="/app.js"></script><noscript>Enable JavaScript</noscript>'
        self.assertIn("no visible text", self.compare(shell, self.BEFORE, 2))

    def test_a_missing_file_is_refused(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "missing-before.html", "missing-after.html"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(2, result.returncode)
        self.assertIn("missing-before.html", result.stderr)


if __name__ == "__main__":
    unittest.main()
