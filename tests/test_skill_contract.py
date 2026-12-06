"""Every packaged skill must satisfy the skill contract.

The contract is stated in
`skill-forge/skills/skill-forge/references/skill-package-contract.md` and
enforced by `skill-forge/skills/skill-audit/scripts/audit_skills.py`. This test
runs the auditor over this repository so a half-published skill fails the suite
instead of shipping.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDITOR = (
    ROOT / "skill-forge" / "skills" / "skill-audit" / "scripts" / "audit_skills.py"
)
CONTRACT = (
    ROOT
    / "skill-forge"
    / "skills"
    / "skill-forge"
    / "references"
    / "skill-package-contract.md"
)


def audit(*args: str, root: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(AUDITOR), "--root", str(root), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


class SkillContractTests(unittest.TestCase):
    def test_korean_discovery_requires_host_policy_and_both_routing_cases(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            package = root / "sample" / "skills" / "sample"
            shutil.copytree(ROOT / "review-me" / "skills" / "review-me", package)
            skill_md = package / "SKILL.md"
            descriptor = package / "agents" / "openai.yaml"
            evals = package / "evals" / "evals.json"
            payload = json.loads(evals.read_text())
            payload["skill_name"] = "sample"
            payload["routing"] = [
                {"prompt": "$sample 이 설계를 질문으로 검토해줘", "expected_skill": "sample"},
                {"prompt": "이 설계의 용어를 설명해줘", "expected_skill": None},
            ]
            evals.write_text(json.dumps(payload))
            skill_md.write_text(
                "---\nname: sample\ndescription: Use only when invoked as /sample or $sample.\n"
                "disable-model-invocation: true\n---\n"
            )
            interface = (
                'interface:\n  display_name: "Sample"\n  short_description: "Review a plan"\n'
                '  default_prompt: "Use $sample"\n'
            )

            def issues() -> set[str]:
                result = audit("--skill", "sample", "--format", "json", root=root)
                return {item["rule"] for item in json.loads(result.stdout)["violations"]}

            descriptor.write_text(interface)
            self.assertIn("C4", issues())
            descriptor.write_text(interface + "policy:\n  allow_implicit_invocation: false\n")
            self.assertFalse({"C2", "C4", "C6"} & issues())
            payload["routing"].append({"prompt": "이 설계 검토해줘", "expected_skill": "sample"})
            evals.write_text(json.dumps(payload))
            self.assertIn("C6", issues())
            payload["routing"].pop()
            payload["routing"].pop()
            evals.write_text(json.dumps(payload))
            self.assertIn("C6", issues())
            skill_md.write_text(
                "---\nname: sample\ndescription: Use when asked to review a plan, /sample or $sample.\n---\n"
            )
            self.assertTrue({"C2", "C4", "C6"} <= issues())

    def test_repository_satisfies_every_contract_rule(self) -> None:
        result = audit()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("Contract satisfied", result.stdout)

    def test_every_packaged_skill_was_audited(self) -> None:
        payload = json.loads(audit("--format", "json").stdout)
        self.assertEqual(
            len(list(ROOT.glob("*/skills/*/SKILL.md"))), payload["packaged_skills"]
        )
        self.assertEqual([], payload["violations"])

    def test_every_skill_ships_evals(self) -> None:
        for skill_md in sorted(ROOT.glob("*/skills/*/SKILL.md")):
            name = skill_md.parent.name
            evals = skill_md.parent / "evals" / "evals.json"
            with self.subTest(skill=name):
                self.assertTrue(evals.is_file(), f"{name} ships no evals")
                payload = json.loads(evals.read_text(encoding="utf-8"))
                self.assertEqual(name, payload["skill_name"])
                self.assertGreaterEqual(len(payload["evals"]), 3)
                for item in payload["evals"]:
                    self.assertGreaterEqual(len(item["assertions"]), 2)

    def test_invocation_mode_matches_the_opening_clause(self) -> None:
        for skill_md in sorted(ROOT.glob("*/skills/*/SKILL.md")):
            frontmatter = skill_md.read_text(encoding="utf-8").split("---\n", 2)[1]
            selector_only = "description: Use only when" in frontmatter
            declared = "disable-model-invocation: true" in frontmatter
            with self.subTest(skill=skill_md.parent.name):
                self.assertEqual(selector_only, declared)

    def test_the_installer_accepts_every_packaged_skill(self) -> None:
        # The installer parses frontmatter with a strict YAML parser and skips
        # a skill it cannot read, so a skill can pass the audit and still never
        # install. Run the real installer over the whole tree.
        packaged = sorted(path.parent.name for path in ROOT.glob("*/skills/*/SKILL.md"))
        environment = os.environ.copy()
        environment.update({"NO_COLOR": "1", "FORCE_COLOR": "0"})

        with tempfile.TemporaryDirectory() as target:
            subprocess.run(["git", "init", "-q"], cwd=target, check=True)
            result = subprocess.run(
                [
                    "npx",
                    "--yes",
                    "skills",
                    "add",
                    str(ROOT),
                    "--skill",
                    "*",
                    "--agent",
                    "codex",
                    "--copy",
                    "--yes",
                    "--full-depth",
                ],
                cwd=target,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=180,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stdout)
            installed = sorted(
                path.name for path in (Path(target) / ".agents" / "skills").iterdir()
            )
            self.assertEqual(packaged, installed, result.stdout)

    def test_contract_document_and_auditor_cover_the_same_rules(self) -> None:
        document = CONTRACT.read_text(encoding="utf-8")
        auditor = AUDITOR.read_text(encoding="utf-8")
        for index in range(1, 10):
            rule = f"C{index}"
            with self.subTest(rule=rule):
                self.assertIn(f"## {rule}", document)
                self.assertIn(f'"{rule}"', auditor)


if __name__ == "__main__":
    unittest.main()
