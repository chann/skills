import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    ROOT / "unslop" / "skills" / "effective-writing" / "scripts" / "lint_prose.py"
)
CLEAN = "0 error(s), 0 warning(s)\n"

CLEAN_KO = (
    "배포 스크립트는 빌드 결과를 gh-pages 브랜치에 올린다. 실패하면 이전 "
    "커밋이 그대로 남는다.\n\n로컬에서 확인한 결과는 세 번 모두 같았다.\n"
)
CLEAN_EN = (
    "The deploy script pushes the build output to the gh-pages branch. If it "
    "fails, the previous commit stays live.\n\nThe local run gave the same "
    "result three times.\n"
)

# rule id -> (positive examples, near-miss negative)
CASES = {
    "R1": (["See turn0search0 for it.\n", "Text.[oaicite:0]{index=0}\n",
            "Cited [web:1] here.\n"],
           "Turn zero searched the file twice.\n"),
    "R2": (["Dear [Your Name], hello.\n", "Visit INSERT_SOURCE_URL now.\n",
            "Dated 2025-XX-XX today.\n", "Lorem ipsum dolor.\n",
            "[회사명]의 담당자 ○○○ 입니다.\n", "[링크 삽입]\n"],
           "See [Link to the docs](https://example.com/docs) for 2025-01-02.\n"),
    "R3": (["Certainly! Here is the summary.\n",
            "As an AI language model, I cannot.\n",
            "As of my last knowledge update, v3 is current.\n",
            "물론입니다! 정리했습니다.\n"],
           "Of course the build passes; we shipped it.\n"),
    "R4": (["Read https://example.com/a?utm_source=news&id=2 today.\n",
            "Read https://example.com/a?id=2&fbclid=abc today.\n"],
           "Read https://example.com/a?id=2 and the utm_source column.\n"),
    "R5": (["In this section, we will cover the cache.\n",
            "As mentioned above, the cache is cold.\n",
            "Let's dive into the cache.\n", "In conclusion, it works.\n",
            "이 문서에서는 캐시 구조를 살펴본다.\n",
            "앞서 살펴본 것처럼 캐시는 비어 있다.\n", "결론적으로 동작한다.\n"],
           "In this section of the file the cache is cleared.\n"
           "이 문서는 캐시가 비는 순간을 기록한다.\n"),
    "R6": (["Experts say the cache is slow.\n", "Studies show a gain.\n",
            "It is widely believed to be safe.\n",
            "전문가들은 캐시가 느리다고 말한다.\n",
            "업계에서는 이 방식을 선호한다.\n",
            "이 방식은 안전하다고 알려져 있다.\n",
            "많은 개발자가 이 설정을 끕니다.\n"],
           "The 2024 Postgres benchmark shows a gain.\n"
           "김 팀장은 캐시가 느리다고 말했다.\n"),
    "R7": (["The cache — cold at start — is slow.\n"],
           "The cache — cold at start, warm later.\n\n"
           "- one — two — three\n"),
    "R8": (["We **fix** the **cache** and the **index** now.\n"],
           "We **fix** the **cache** and the index now.\n\n"
           "- **a** **b** **c** **d**\n"),
    "R9": (["One short claim.\n\nAnother short claim.\n\nA third claim.\n",
            "캐시가 느리다.\n\n인덱스도 느리다.\n\n둘 다 고친다.\n"],
           "One short claim.\n\nAnother short claim.\n\n# Heading\n\n"
           "A third claim.\n"),
    "R10": (["## \U0001F680 Launch plan\n"], "## Launch plan\n"),
    "R11": (["Sure! I will review it today.\n", "I hope this helps.\n",
             "Let me know if you want me to split it.\n",
             "도움이 되었으면 좋겠습니다.\n",
             "궁금한 점이 있으시면 언제든 회신해 주세요.\n"],
            "Make sure the hope field helps the parser.\n"),
}


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


class LintProseTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def lint(self, text):
        path = self.tmp / "doc.md"
        path.write_text(text, encoding="utf-8")
        return run(str(path))

    @staticmethod
    def rules(result):
        return {line.split()[2] for line in result.stdout.splitlines()[:-1]}

    def test_each_rule_fires_on_positives(self) -> None:
        for rule, (positives, _) in CASES.items():
            for text in positives:
                with self.subTest(rule=rule, text=text):
                    self.assertIn(rule, self.rules(self.lint(text)))

    def test_each_rule_is_silent_on_its_near_miss(self) -> None:
        for rule, (_, negative) in CASES.items():
            with self.subTest(rule=rule):
                self.assertNotIn(rule, self.rules(self.lint(negative)))

    def test_clean_paragraphs_have_no_findings(self) -> None:
        for text in (CLEAN_KO, CLEAN_EN, CLEAN_KO + "\n" + CLEAN_EN):
            with self.subTest(text=text[:20]):
                result = self.lint(text)
                self.assertEqual(0, result.returncode)
                self.assertEqual(CLEAN, result.stdout)

    def test_fenced_code_is_never_checked(self) -> None:
        for rule, (positives, _) in CASES.items():
            for body in positives:
                for fence in ("```", "~~~text"):
                    text = f"{fence}\n{body}{fence[:3]}\n"
                    with self.subTest(rule=rule, text=text):
                        self.assertEqual(CLEAN, self.lint(text).stdout)

    def test_inline_code_is_never_checked(self) -> None:
        for rule, (positives, _) in CASES.items():
            if rule in ("R9", "R10"):
                continue
            for body in positives:
                text = f"Run `{body.strip()}` first.\n"
                with self.subTest(rule=rule, text=text):
                    self.assertEqual(CLEAN, self.lint(text).stdout)

    def test_code_between_paragraphs_does_not_hide_prose_findings(self) -> None:
        text = "```\nx\n```\n\nCertainly! Done.\n"
        self.assertEqual({"R3"}, self.rules(self.lint(text)))

    def test_output_format_and_line_numbers(self) -> None:
        path = self.tmp / "doc.md"
        path.write_text("Fine line.\n\nCertainly! Sure.\n", encoding="utf-8")
        result = run(str(path))
        self.assertEqual(
            [f"{path}:3: error R3 assistant-chatter: Certainly!",
             "1 error(s), 0 warning(s)"],
            result.stdout.splitlines(),
        )

    def test_exit_codes(self) -> None:
        self.assertEqual(0, self.lint(CLEAN_EN).returncode)
        warned = self.lint("Experts say so.\n")
        self.assertEqual(0, warned.returncode)
        self.assertIn("0 error(s), 1 warning(s)", warned.stdout)
        self.assertEqual(1, self.lint("[Your Name]\n").returncode)

    def test_usage_and_input_errors_exit_2(self) -> None:
        bad = self.tmp / "bad.md"
        bad.write_bytes(b"\xff\xfe\x00bad\x80")
        for args in (
            [],
            [str(self.tmp / "missing.md")],
            [str(self.tmp)],
            [str(bad)],
            ["--help"],
        ):
            with self.subTest(args=args):
                result = run(*args)
                self.assertEqual(2, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertTrue(result.stderr)

    def test_one_bad_path_prevents_any_output(self) -> None:
        good = self.tmp / "good.md"
        good.write_text("[Your Name]\n", encoding="utf-8")
        result = run(str(good), str(self.tmp / "missing.md"))
        self.assertEqual(2, result.returncode)
        self.assertEqual("", result.stdout)

    def test_stdin_dash(self) -> None:
        result = run("-", stdin="Certainly! Done.\n")
        self.assertEqual(1, result.returncode)
        self.assertIn("-:1: error R3", result.stdout)
        self.assertEqual(0, run("-", stdin=CLEAN_KO).returncode)

    def test_stdin_that_is_not_utf8_exits_2(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "-"],
            input=b"\xff\xfe bad",
            capture_output=True,
            check=False,
        )
        self.assertEqual(2, result.returncode)

    def test_multiple_files_are_summed(self) -> None:
        a = self.tmp / "a.md"
        b = self.tmp / "b.md"
        a.write_text("[Your Name]\n", encoding="utf-8")
        b.write_text("Experts say so.\n", encoding="utf-8")
        result = run(str(a), str(b))
        self.assertEqual(1, result.returncode)
        self.assertEqual(
            "1 error(s), 1 warning(s)", result.stdout.splitlines()[-1]
        )

    def test_front_matter_is_skipped(self) -> None:
        text = "---\ndescription: Certainly! [Your Name]\n---\n\nPlain text.\n"
        self.assertEqual(CLEAN, self.lint(text).stdout)

    def test_a_leading_thematic_break_is_not_front_matter(self) -> None:
        text = "---\n\nCertainly! Here is the intro.\n\n---\n\nBody.\n"
        self.assertIn("R3", self.rules(self.lint(text)))

    def test_closing_offers_warn_but_never_fail(self) -> None:
        result = self.lint("Can you review it by Friday? Let me know if you want a call.\n")
        self.assertEqual(0, result.returncode)
        self.assertIn("R11", self.rules(result))

    def test_ordinary_identifiers_and_link_text_are_not_placeholders(self) -> None:
        for text in (
            "Call insert_many to write rows and paste_buffer for the clipboard.\n",
            "Set where_here in the config.\n",
            "Open [Your account settings][settings].\n\n"
            "[settings]: https://example.com/settings\n",
            "Press [Enter] to continue.\n",
        ):
            with self.subTest(text=text):
                self.assertNotIn("R2", self.rules(self.lint(text)))
        self.assertIn("R2", self.rules(self.lint("Type [Enter your name].\n")))

    def test_fences_inside_lists_and_quotes_are_masked(self) -> None:
        for text in (
            "- item\n\n    ```\n    Certainly! [Your Name] turn0search0\n    ```\n",
            "> ```\n> Certainly! See [Your Name].\n> ```\n",
        ):
            with self.subTest(text=text):
                self.assertEqual(CLEAN, self.lint(text).stdout)

    def test_inline_code_that_wraps_a_line_is_masked(self) -> None:
        text = "Text with `multi\nline [Your Name] span` end.\n"
        self.assertEqual(CLEAN, self.lint(text).stdout)

    def test_typographic_symbols_in_headings_are_not_emoji(self) -> None:
        for heading in ("## Done ✓\n", "## Next → deploy\n"):
            with self.subTest(heading=heading):
                self.assertNotIn("R10", self.rules(self.lint(heading)))

    def test_block_excerpts_keep_inline_code(self) -> None:
        text = "Run `make` — then `test` — to check.\n"
        result = self.lint(text)
        self.assertIn("R7 dash-density: Run `make` — then `test`", result.stdout)


if __name__ == "__main__":
    unittest.main()
