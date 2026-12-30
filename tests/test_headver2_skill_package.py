import json
import os
import subprocess
import tempfile
import unittest
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "headver2"
SKILL = PACKAGE / "skills" / "headver2"
SCRIPT = SKILL / "scripts" / "headver2.sh"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def seoul(moment: str) -> str:
    """Unix seconds of a wall-clock moment in Asia/Seoul."""
    return str(int(datetime.fromisoformat(f"{moment}+09:00").timestamp()))


class HeadVer2SkillPackageTests(unittest.TestCase):
    def test_plugin_shape_is_complete(self) -> None:
        expected = (
            PACKAGE / ".claude-plugin" / "plugin.json",
            PACKAGE / "README.md",
            PACKAGE / "README.ko.md",
            PACKAGE / "commands" / "headver2.md",
            SKILL / "SKILL.md",
            SKILL / "agents" / "openai.yaml",
            SKILL / "evals" / "evals.json",
            SCRIPT,
        )
        for path in expected:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())
        self.assertTrue(os.access(SCRIPT, os.X_OK))

    def test_plugin_metadata(self) -> None:
        metadata = json.loads(read(PACKAGE / ".claude-plugin" / "plugin.json"))
        self.assertEqual("headver2", metadata["name"])
        self.assertEqual("0.1.0", metadata["version"])

    def test_interfaces_publish_both_selectors(self) -> None:
        front = read(SKILL / "SKILL.md").split("---\n", 2)[1]
        command = read(PACKAGE / "commands" / "headver2.md")
        self.assertIn("name: headver2\n", front)
        self.assertIn("description: Use when", front)
        self.assertIn("/headver2", front)
        self.assertIn("$headver2", front)
        self.assertIn("$headver2", read(SKILL / "agents" / "openai.yaml"))
        self.assertIn("Use the **headver2** skill", command)
        self.assertIn("$ARGUMENTS", command)

    def test_readmes_document_exact_installs_and_selectors(self) -> None:
        for path in (PACKAGE / "README.md", PACKAGE / "README.ko.md"):
            with self.subTest(path=path.relative_to(ROOT)):
                text = read(path)
                self.assertEqual(2, text.count("chann/skills --skill headver2"))
                self.assertIn("/headver2", text)
                self.assertIn("$headver2", text)
                self.assertIn("scripts/headver2.sh", text)

    def test_evals_cover_the_gates_and_route_korean_requests(self) -> None:
        payload = json.loads(read(SKILL / "evals" / "evals.json"))
        joined = json.dumps(payload["evals"], ensure_ascii=False)
        for gate in ("head 0", "0.261230.2", "Runs bump exactly once", "^1.2.0"):
            with self.subTest(gate=gate):
                self.assertIn(gate, joined)
        expected = {route["expected_skill"] for route in payload["routing"]}
        self.assertEqual({"headver2", "git-commit"}, expected)


class HeadVer2ScriptTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        self.run_script("init", "0", "Asia/Seoul")

    def run_script(self, *args: str, at: str = "2026-12-30T12:00:00", code: int = 0) -> str:
        result = subprocess.run(
            ["sh", str(SCRIPT), *args],
            cwd=self.project,
            env={**os.environ, "HEADVER2_NOW": seoul(at)},
            capture_output=True,
            text=True,
        )
        self.assertEqual(code, result.returncode, result.stderr)
        return result.stdout.strip()

    def test_patch_counts_within_a_week(self) -> None:
        self.assertEqual("0.2653.0", self.run_script("bump"))
        self.assertEqual("0.2653.1", self.run_script("bump"))
        self.assertEqual("0.2653.1", self.run_script("current"))

    def test_monday_restarts_patch(self) -> None:
        self.assertEqual("0.2652.0", self.run_script("bump", at="2026-12-27T12:00:00"))
        self.assertEqual("0.2652.1", self.run_script("bump", at="2026-12-27T23:59:59"))
        self.assertEqual("0.2653.0", self.run_script("bump", at="2026-12-28T00:00:00"))

    def test_week_53_to_week_1_restarts_patch(self) -> None:
        self.assertEqual("0.2653.0", self.run_script("bump"))
        self.assertEqual("0.2653.1", self.run_script("bump", at="2027-01-03T23:59:59"))
        self.assertEqual("0.2701.0", self.run_script("bump", at="2027-01-04T00:00:00"))

    def test_raising_head_keeps_counting(self) -> None:
        self.assertEqual("0.2653.0", self.run_script("bump"))
        state = self.project / ".headver2"
        state.write_text(read(state).replace("head=0", "head=1"), encoding="utf-8")
        self.assertEqual("1.2653.1", self.run_script("bump"))

    def test_an_earlier_clock_is_refused(self) -> None:
        self.run_script("bump", at="2027-01-04T00:00:00")
        state = read(self.project / ".headver2")
        self.run_script("bump", code=1)
        self.assertEqual(state, read(self.project / ".headver2"))


if __name__ == "__main__":
    unittest.main()
