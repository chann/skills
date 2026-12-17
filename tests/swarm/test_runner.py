import importlib.util
import json
import os
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "swarm" / "skills" / "swarm" / "scripts" / "swarm.py"

SPEC = importlib.util.spec_from_file_location("swarm_helper", SCRIPT)
assert SPEC and SPEC.loader
swarm = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(swarm)


def write_executable(directory: Path, name: str, body: str) -> None:
    path = directory / name
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)


CLAUDE = """#!/bin/sh
if [ "$1" = "--version" ]; then echo "2.1.0"; exit 0; fi
if [ "$1" = "auth" ]; then echo '{"loggedIn":true}'; exit 0; fi
cat >/dev/null
if [ -n "$GUARD_TOUCH" ]; then echo changed > "$GUARD_TOUCH"; fi
echo '{"result":"reviewed","is_error":false,"session_id":"sess-1"}'
"""

CODEX = """#!/bin/sh
if [ "$1" = "--version" ]; then echo "codex 1.2.3"; exit 0; fi
if [ "$1" = "login" ]; then echo "Logged in using ChatGPT"; exit 0; fi
exit 0
"""

OPENCODE_OLD = """#!/bin/sh
if [ "$1" = "--version" ]; then echo "1.9.0"; exit 0; fi
exit 0
"""

OPENCODE_LOGGED = """#!/bin/sh
echo "$@" >> "$CALL_LOG"
if [ "$1" = "--version" ]; then echo "2.1.0"; exit 0; fi
if [ "$1" = "run" ]; then cat >/dev/null; echo '{"type":"text","sessionID":"ses-1","part":{"text":"PASS"}}'; fi
exit 0
"""

GROK = """#!/bin/sh
echo "$@" >> "$CALL_LOG"
if [ "$1" = "--version" ]; then echo "grok 1.0.112"; exit 0; fi
if [ "$1" = "models" ]; then echo "${GROK_LOGIN:-You are logged in with grok.com.}"; exit 0; fi
if [ "$1" = "sessions" ]; then exit 0; fi
cat >/dev/null
echo '{"type":"result","is_error":false,"session_id":"grok-1","result":"PASS"}'
"""

OPENCODE_NEW = """#!/bin/sh
if [ "$1" = "--version" ]; then echo "2.1.0"; exit 0; fi
if [ "$1" = "auth" ]; then exit 0; fi
exit 0
"""

PI = """#!/bin/sh
echo "$@" >> "$CALL_LOG"
if [ "$1" = "--version" ]; then echo "1.10.0"; exit 0; fi
case "$*" in *--list-models*) echo "${PI_MODELS:-provider  model
ollama    deepseek-v4.1-flash:1214-cloud}"; exit 0;; esac
cat >/dev/null
echo '{"type":"session","version":3,"id":"pi-1","cwd":"/repo"}'
echo '{"type":"message_end","message":{"role":"assistant","content":[{"type":"text","text":"PASS"}],"stopReason":"stop"}}'
"""


def step(task_id: str, route_id: str, vendor: str, **extra: object) -> dict:
    payload = {
        "task_id": task_id,
        "route_id": route_id,
        "vendor": vendor,
        "vision": False,
        "rationale": "Code review fits this authenticated model and the weekly bucket still has room.",
        "quota_note": "unknown",
        "fallbacks": [],
    }
    payload.update(extra)
    return payload


class RunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        self._path = os.environ.get("PATH")

    def tearDown(self) -> None:
        if self._path is None:
            os.environ.pop("PATH", None)
        else:
            os.environ["PATH"] = self._path

    def test_old_opencode_is_not_usable_and_one_agent_is_not_heterogeneous(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as raw:
            bin_dir = Path(raw)
            write_executable(bin_dir, "claude", CLAUDE)
            write_executable(bin_dir, "opencode", OPENCODE_OLD)
            os.environ["PATH"] = str(bin_dir)
            payload = swarm.probe_agents(True)
        by_agent = {item["agent"]: item for item in payload["agents"]}
        self.assertTrue(by_agent["claude-code"]["usable"])
        self.assertTrue(by_agent["claude-code"]["auth_ok"])
        self.assertFalse(by_agent["opencode"]["usable"])
        self.assertFalse(payload["heterogeneous"])

    def test_plan_rejects_a_shared_vendor_and_an_invented_quota(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "usage.txt"
            source.write_text("Current week (all models): 12% used\n", encoding="utf-8")
            plan = {
                "task": "code_review",
                "steps": [
                    step("one", "claude-code/anthropic/claude-opus", "anthropic"),
                    step("two", "codex/openai/gpt", "anthropic"),
                ],
            }
            errors = swarm.validate_plan(plan, None)
            self.assertTrue(any("different vendors" in error for error in errors))

            invented = {
                "task": "code_review",
                "steps": [
                    step(
                        "one",
                        "claude-code/anthropic/claude-opus",
                        "anthropic",
                        quota_note="weekly 40% used",
                        quota_source=str(source),
                    )
                ],
            }
            errors = swarm.validate_plan(invented, None)
            self.assertTrue(any("quota_note" in error for error in errors))

            copied = {
                "task": "code_review",
                "steps": [
                    step(
                        "one",
                        "claude-code/anthropic/claude-opus",
                        "anthropic",
                        quota_note="weekly 12% used",
                        quota_source=str(source),
                    )
                ],
            }
            self.assertEqual([], swarm.validate_plan(copied, None))

    def test_invocation_postures_match_the_cli_contract(self) -> None:
        claude = swarm.build_invocation(
            {
                "agent": "claude-code",
                "binary": "claude",
                "model": "claude-opus",
                "provider": "anthropic",
                "sandbox": "read-only",
                "no_tools": True,
                "prompt": "review",
            }
        )
        self.assertIn("--tools", claude["argv"])
        self.assertIn("--no-session-persistence", claude["argv"])
        self.assertTrue(claude["tools_enforced"])

        codex = swarm.build_invocation(
            {
                "agent": "codex",
                "binary": "codex",
                "model": "gpt",
                "provider": "openai",
                "sandbox": "read-only",
                "prompt": "review",
                "output_file": "out.md",
            }
        )
        self.assertEqual(codex["argv"][:4], ["codex", "--no-daemon", "exec", "--ephemeral"])
        self.assertIn('sandbox_mode="read-only"', codex["argv"])
        self.assertFalse(codex["tools_enforced"])
        self.assertEqual(codex["argv"][-1], "-")

        opencode = swarm.build_invocation(
            {
                "agent": "opencode",
                "binary": "opencode",
                "model": "deepseek-flash",
                "provider": "deepseek",
                "sandbox": "read-only",
                "prompt": "review",
            }
        )
        self.assertIn("plan", opencode["argv"])
        self.assertNotIn("--auto", opencode["argv"])
        self.assertIn("OPENCODE_CONFIG_CONTENT", opencode["env"])

        agy = swarm.build_invocation(
            {
                "agent": "antigravity",
                "binary": "agy",
                "model": "gemini",
                "provider": "google",
                "sandbox": "read-only",
                "add_dirs": ["/tmp/outside"],
                "prompt": "look",
            }
        )
        self.assertEqual(agy["argv"][-2:], ["--print", ""])
        self.assertLess(agy["argv"].index("--add-dir"), agy["argv"].index("--print"))
        event = json.loads(agy["stdin"])
        self.assertEqual(event["message"]["content"], "look")

    def test_parsers_do_not_treat_the_answer_as_a_quota_failure(self) -> None:
        parsed = swarm.parse_claude(
            'warning: brace {not json}\n{"result":"first","is_error":false}\n{"result":"final answer","is_error":false,"session_id":"s"}'
        )
        self.assertEqual("final answer", parsed["text"])
        self.assertIsNone(
            swarm.classify_failure(0, "test output mentioned 429 inside the model answer", parsed)
        )
        self.assertEqual(
            "quota",
            swarm.classify_failure(1, "HTTP 429 quota exceeded", {"text": ""}),
        )
        agy = swarm.parse_agy(
            '{"event":"result","result":{"status":"SUCCESS","response":""}}',
            'jetski: no output produced — auto-denied',
        )
        self.assertEqual("permission", swarm.classify_failure(0, "jetski: auto-denied", agy))
        usage = swarm.parse_claude_usage("no table here")
        self.assertEqual("unknown", usage["status"])

    def test_run_writes_the_result_and_redacts_secrets(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            bin_dir = root / "bin"
            repo = root / "repo"
            cache = root / "cache"
            bin_dir.mkdir()
            repo.mkdir()
            write_executable(bin_dir, "claude", CLAUDE)
            write_executable(bin_dir, "codex", CODEX)
            os.environ["PATH"] = str(bin_dir) + os.pathsep + (self._path or "")
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Test",
                "GIT_AUTHOR_EMAIL": "t@example.com",
                "GIT_COMMITTER_NAME": "Test",
                "GIT_COMMITTER_EMAIL": "t@example.com",
            }
            (repo / "keep.txt").write_text("a\n", encoding="utf-8")
            subprocess.run(["git", "add", "keep.txt"], cwd=repo, check=True, env=env)
            subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, env=env, capture_output=True)
            probe_code = swarm.main(["--cache-dir", str(cache), "probe", "--check-auth", "--json"])
            self.assertEqual(0, probe_code)
            plan = {
                "task": "code_review",
                "steps": [
                    step(
                        "review",
                        "claude-code/anthropic/claude-opus",
                        "anthropic",
                        rationale="Code review fits Claude and the weekly bucket still has room. api_key=supersecretvalue",
                    )
                ],
            }
            plan_path = root / "plan.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            plan_code = swarm.main(
                ["--cache-dir", str(cache), "plan", "--run-id", "run1", "--file", str(plan_path)]
            )
            self.assertEqual(0, plan_code, "plan should accept an authenticated Claude route")
            saved = (cache / "runs" / "run1" / "plan.json").read_text(encoding="utf-8")
            self.assertNotIn("supersecretvalue", saved)
            prompt = root / "task.md"
            prompt.write_text("Review keep.txt.\n", encoding="utf-8")
            dry = swarm.main(
                [
                    "--cache-dir",
                    str(cache),
                    "run",
                    "--run-id",
                    "run1",
                    "--task-id",
                    "review",
                    "--prompt-file",
                    str(prompt),
                    "--cwd",
                    str(repo),
                    "--sandbox",
                    "read-only",
                    "--dry-run",
                ]
            )
            self.assertEqual(0, dry)
            code = swarm.main(
                [
                    "--cache-dir",
                    str(cache),
                    "run",
                    "--run-id",
                    "run1",
                    "--task-id",
                    "review",
                    "--prompt-file",
                    str(prompt),
                    "--cwd",
                    str(repo),
                    "--sandbox",
                    "read-only",
                    "--write-set",
                    "keep.txt",
                ]
            )
            self.assertEqual(0, code)
            result = (cache / "runs" / "run1" / "review" / "result.md").read_text(encoding="utf-8")
            self.assertIn("reviewed", result)
            meta = json.loads((cache / "runs" / "run1" / "review" / "meta.json").read_text(encoding="utf-8"))
            self.assertEqual("ok", meta["status"])
            self.assertTrue(meta["write_set_ok"])
            self.assertEqual("Claude Code", meta["official_agent"])

            kept = swarm.main(
                [
                    "--cache-dir",
                    str(cache),
                    "run",
                    "--run-id",
                    "run1",
                    "--task-id",
                    "review",
                    "--prompt-file",
                    str(prompt),
                    "--cwd",
                    str(repo),
                    "--sandbox",
                    "read-only",
                    "--keep-session",
                ]
            )
            self.assertEqual(0, kept)
            sessions = json.loads((cache / "runs" / "run1" / "sessions.json").read_text(encoding="utf-8"))
            self.assertEqual("sess-1", sessions["review"]["session_id"])

            os.environ["GUARD_TOUCH"] = str(repo / "sneak.txt")
            guarded = swarm.main(
                [
                    "--cache-dir",
                    str(cache),
                    "run",
                    "--run-id",
                    "run1",
                    "--task-id",
                    "review",
                    "--prompt-file",
                    str(prompt),
                    "--cwd",
                    str(repo),
                    "--sandbox",
                    "read-only",
                    "--guard",
                ]
            )
            os.environ.pop("GUARD_TOUCH", None)
            self.assertEqual(1, guarded)
            guarded_meta = json.loads(
                (cache / "runs" / "run1" / "review" / "meta.json").read_text(encoding="utf-8")
            )
            self.assertEqual("mutated", guarded_meta["error_class"])

            mark = swarm.main(
                [
                    "--cache-dir",
                    str(cache),
                    "mark",
                    "--run-id",
                    "run1",
                    "--task-id",
                    "review",
                    "--insignificant",
                    "--outcome-summary",
                    "No actionable issues.",
                ]
            )
            self.assertEqual(0, mark)
            report = swarm.main(
                ["--cache-dir", str(cache), "report", "--run-id", "run1", "--only-significant"]
            )
            self.assertEqual(0, report)
            shown = (cache / "runs" / "run1" / "report.md").read_text(encoding="utf-8")
            self.assertIn("No tasks recorded.", shown)

    def test_one_named_worker_model_can_take_every_slice(self) -> None:
        route = "grok/xai/grok-4.7-build-fast"
        plan = {
            "task": "code_generation",
            "pin_model": "grok-4.7-build-fast",
            "distinct_vendors": False,
            "steps": [step("api", route, "xai"), step("web", route, "xai")],
        }
        self.assertEqual([], swarm.validate_plan(plan, None))
        plan["distinct_vendors"] = True
        self.assertTrue(
            any("different vendors" in error for error in swarm.validate_plan(plan, None))
        )

    def test_routes_accept_tagged_and_namespaced_model_ids(self) -> None:
        for route, model in (
            ("pi/ollama/deepseek-v4.1-flash:1214-cloud", "deepseek-v4.1-flash:1214-cloud"),
            ("pi/openrouter/deepseek/deepseek-v4.1-flash-1214", "deepseek/deepseek-v4.1-flash-1214"),
        ):
            self.assertEqual(model, swarm.parse_route(route)[2])
        with self.assertRaises(ValueError):
            swarm.parse_route("pi/ollama/--no-tools")

    def test_pi_posture_is_the_set_of_tools_it_is_given(self) -> None:
        def run(**extra: object) -> dict:
            spec = {
                "agent": "pi",
                "binary": "pi",
                "model": "deepseek-v4.1-flash:1214-cloud",
                "provider": "ollama",
                "sandbox": "read-only",
                "prompt": "review",
                **extra,
            }
            return swarm.build_invocation(spec)

        def tools(invocation: dict) -> set[str]:
            argv = invocation["argv"]
            return set(argv[argv.index("--tools") + 1].split(","))

        read_only = run()
        argv = read_only["argv"]
        self.assertEqual("ollama/deepseek-v4.1-flash:1214-cloud", argv[argv.index("--model") + 1])
        self.assertEqual({"read", "grep", "find", "ls"}, tools(read_only))
        self.assertIn("--no-mcp", argv)
        self.assertIn("--no-session", argv)
        self.assertTrue(read_only["tools_enforced"])

        write = run(sandbox="workspace-write")
        self.assertEqual({"read", "grep", "find", "ls", "edit", "write"}, tools(write))
        self.assertFalse(write["tools_enforced"])
        self.assertIn("bash", tools(run(sandbox="workspace-write", allow_shell=True)))
        self.assertNotIn("--tools", run(sandbox="bypass")["argv"])
        self.assertIn("--no-tools", run(no_tools=True)["argv"])

        resumed = run(resume_session="pi-1")["argv"]
        self.assertEqual("pi-1", resumed[resumed.index("--session") + 1])
        self.assertNotIn("--no-session", resumed)

    def test_ollama_routes_point_each_agent_at_the_daemon(self) -> None:
        tag = "deepseek-v4.1-flash:1214-cloud"

        def run(agent: str, provider: str = "ollama", **extra: object) -> dict:
            spec = {"agent": agent, "binary": agent, "model": tag, "provider": provider,
                    "sandbox": "read-only", "prompt": "review", **extra}
            return swarm.build_invocation(spec)

        os.environ.pop("OLLAMA_HOST", None)
        claude = run("claude-code")
        self.assertEqual("http://127.0.0.1:11434", claude["env"]["ANTHROPIC_BASE_URL"])
        self.assertEqual("", claude["env"]["ANTHROPIC_API_KEY"])
        for slot in ("HAIKU", "SONNET", "OPUS"):
            self.assertEqual(tag, claude["env"][f"ANTHROPIC_DEFAULT_{slot}_MODEL"])
        self.assertEqual(tag, claude["argv"][claude["argv"].index("--model") + 1])
        self.assertTrue(claude["tools_enforced"])
        self.assertEqual({}, run("claude-code", "anthropic")["env"])

        os.environ["OLLAMA_HOST"] = "127.0.0.1:11435"
        self.addCleanup(os.environ.pop, "OLLAMA_HOST", None)
        codex = run("codex", output_file="out.md")
        argv = codex["argv"]
        self.assertEqual("ollama", argv[argv.index("--local-provider") + 1])
        self.assertIn("--oss", argv)
        self.assertIn('sandbox_mode="read-only"', argv)
        self.assertEqual("http://127.0.0.1:11435/v1", codex["env"]["CODEX_OSS_BASE_URL"])
        self.assertNotIn("--oss", run("codex", "openai")["argv"])

        pichan = run("pichan")["argv"]
        self.assertEqual(f"ollama/{tag}", pichan[pichan.index("--model") + 1])
        self.assertEqual("read,grep,find,ls", pichan[pichan.index("--tools") + 1])
        shell = run("pichan", sandbox="workspace-write", allow_shell=True)["argv"]
        self.assertIn("pichan_workflow", shell[shell.index("--tools") + 1].split(","))

    def test_codex_gets_the_model_entry_ollama_launch_writes(self) -> None:
        import tempfile

        show = """#!/bin/sh
cat <<'EOF'
  Model
    context length      1048576
  Capabilities
    completion
    vision
EOF
"""
        with tempfile.TemporaryDirectory() as raw:
            write_executable(Path(raw), "ollama", show)
            os.environ["PATH"] = raw + os.pathsep + "/usr/bin:/bin"
            entry = swarm.codex_catalog("deepseek-v4.1-flash:1214-cloud")["models"][0]
            os.environ["PATH"] = ""
            bare = swarm.codex_catalog("qwen3.6:35b")["models"][0]
        self.assertEqual((1048576, ["text", "image"]), (entry["context_window"], entry["input_modalities"]))
        self.assertEqual((131072, ["text"]), (bare["context_window"], bare["input_modalities"]))
        self.assertFalse(entry["supports_parallel_tool_calls"])
        argv = swarm.build_invocation(
            {"agent": "codex", "binary": "codex", "model": "m", "provider": "ollama",
             "sandbox": "read-only", "prompt": "p", "model_catalog": "/runs/a/codex-models.json"}
        )["argv"]
        self.assertIn('model_catalog_json="/runs/a/codex-models.json"', argv)

    def test_an_ollama_route_belongs_to_the_model_maker(self) -> None:
        tag = "deepseek-v4.1-flash:1214-cloud"
        self.assertEqual("deepseek", swarm.default_vendor("codex", "ollama", tag))
        self.assertEqual("openai", swarm.default_vendor("claude-code", "ollama", "gpt-oss:120b-cloud"))
        self.assertEqual("anthropic", swarm.default_vendor("claude-code", "anthropic", "claude-opus"))
        twice = {
            "task": "code_review",
            "steps": [
                {**step("one", f"claude-code/ollama/{tag}", ""), "vendor": None},
                {**step("two", f"pichan/ollama/{tag}", ""), "vendor": None},
            ],
        }
        self.assertTrue(any("different vendors (deepseek)" in error for error in swarm.validate_plan(twice, None)))

        probe = {
            "checked_auth": True,
            "agents": [{"agent": "claude-code", "official": "Claude Code", "path": "/bin/claude",
                        "usable": True, "auth_ok": False}],
        }
        signed_out = {"task": "code_review", "steps": [step("one", f"claude-code/ollama/{tag}", "deepseek")]}
        self.assertEqual([], swarm.validate_plan(signed_out, probe))
        signed_out["steps"] = [step("one", "claude-code/anthropic/claude-opus", "anthropic")]
        self.assertTrue(any("not an authenticated" in error for error in swarm.validate_plan(signed_out, probe)))

    def test_an_ollama_credit_error_is_quota_on_every_agent(self) -> None:
        claude = swarm.parse_output(
            "claude-code",
            '{"is_error":true,"api_error_status":402,"result":"API Error: 402 Add usage credits or subscribe"}',
            "", "",
        )
        self.assertEqual("quota", swarm.classify_failure(1, "", claude))
        answer = swarm.parse_output("claude-code", '{"is_error":false,"result":"The log shows HTTP 402."}', "", "")
        self.assertIsNone(swarm.classify_failure(0, "", answer))
        codex = swarm.parse_output(
            "codex",
            '{"type":"thread.started","thread_id":"t"}\n{"type":"turn.started"}\n'
            '{"type":"turn.failed","error":{"message":"stream disconnected before completion: '
            'Add usage credits or subscribe and save up to 66%"}}',
            "", "",
        )
        self.assertTrue(codex["is_error"])
        self.assertEqual("quota", swarm.classify_failure(1, "", codex))

    def test_pi_failure_is_read_from_its_event_stream(self) -> None:
        def stream(*messages: dict) -> str:
            rows = [{"type": "session", "id": "pi-1"}]
            rows += [{"type": "message_end", "message": {"role": "assistant", **message}} for message in messages]
            return "\n".join(json.dumps(row) for row in rows)

        tool_turn = {"content": [{"type": "text", "text": "Reading."}], "stopReason": "toolUse"}
        done = swarm.parse_output(
            "pi", stream(tool_turn, {"content": [{"type": "text", "text": "PASS"}], "stopReason": "stop"}), "", ""
        )
        self.assertEqual(("PASS", "pi-1"), (done["text"], done["session_id"]))
        self.assertIsNone(swarm.classify_failure(0, "", done))
        for message, expected in (
            ('402: {"message":"Add usage credits or subscribe"}', "quota"),
            ("Your authentication token has expired. Please try refreshing it.", "auth"),
        ):
            failed = swarm.parse_output(
                "pi", stream({"content": [], "stopReason": "error", "errorMessage": message}), "", ""
            )
            self.assertEqual(expected, swarm.classify_failure(0, "", failed))

    def test_pi_without_models_is_not_authenticated(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as raw:
            write_executable(Path(raw), "pi", PI)
            os.environ["PATH"] = raw + os.pathsep + (self._path or "")
            os.environ["CALL_LOG"] = os.devnull
            self.addCleanup(os.environ.pop, "CALL_LOG", None)
            self.addCleanup(os.environ.pop, "PI_MODELS", None)
            self.assertIs(True, swarm.auth_status("pi", str(Path(raw) / "pi")))
            os.environ["PI_MODELS"] = "Warning: No models available. Use /login to log into a provider."
            self.assertIs(False, swarm.auth_status("pi", str(Path(raw) / "pi")))

    def test_grok_posture_denies_what_the_sandbox_does_not_grant(self) -> None:
        def argv(**extra: object) -> list[str]:
            spec = {
                "agent": "grok",
                "binary": "grok",
                "model": "grok-4.7-build-fast",
                "provider": "xai",
                "sandbox": "read-only",
                "prompt": "review",
                **extra,
            }
            return swarm.build_invocation(spec)["argv"]

        def values(args: list[str], flag: str) -> list[str]:
            return [args[index + 1] for index, item in enumerate(args) if item == flag]

        read_only = argv()
        self.assertEqual(["Edit", "Write"], values(read_only, "--deny"))
        self.assertEqual(["run_terminal_cmd"], values(read_only, "--disallowed-tools"))
        self.assertNotIn("--always-approve", read_only)

        write = argv(sandbox="workspace-write")
        self.assertIn("Edit(./**)", values(write, "--allow"))
        self.assertNotIn("Bash", values(write, "--allow"))
        self.assertNotIn("--always-approve", write)

        shell = argv(sandbox="workspace-write", allow_shell=True)
        self.assertIn("Bash", values(shell, "--allow"))
        self.assertNotIn("--disallowed-tools", shell)
        self.assertIn("--always-approve", argv(sandbox="bypass"))

    def test_grok_failures_are_classified(self) -> None:
        cancelled = '{"type":"result","is_error":true,"result":"partial"}'
        note = "permission required: Execute `make` was not run, as a headless run cannot ask for approval"
        for stdout, stderr, expected in (
            (cancelled, note, "permission"),
            ('{"type":"error","message":"x"}', "Error: Not signed in.", "auth"),
            ('{"type":"error","message":"x"}', 'Error: Invalid params: "unknown model id".', "unavailable"),
        ):
            parsed = swarm.parse_output("grok", stdout, stderr, "")
            self.assertEqual(expected, swarm.classify_failure(1, stderr, parsed))

    def run_worker(self, name: str, body: str, route: str, vendor: str, *flags: str) -> tuple[dict, dict, str]:
        import tempfile

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            bin_dir, cache, log = root / "bin", root / "cache", root / "calls.log"
            bin_dir.mkdir()
            write_executable(bin_dir, name, body)
            os.environ["PATH"] = str(bin_dir) + os.pathsep + (self._path or "")
            os.environ["CALL_LOG"] = str(log)
            self.addCleanup(os.environ.pop, "CALL_LOG", None)
            (root / "task.md").write_text("Review.\n", encoding="utf-8")
            (root / "plan.json").write_text(
                json.dumps({"task": "code_review", "steps": [step("one", route, vendor)]}), encoding="utf-8"
            )
            base = ["--cache-dir", str(cache)]
            self.assertEqual(0, swarm.main([*base, "probe", "--check-auth", "--json"]))
            self.assertEqual(
                0, swarm.main([*base, "plan", "--run-id", "r", "--file", str(root / "plan.json")])
            )
            self.assertEqual(
                0,
                swarm.main(
                    [*base, "run", "--run-id", "r", "--task-id", "one", "--prompt-file", str(root / "task.md"),
                     "--cwd", str(root), "--sandbox", "read-only", *flags]
                ),
            )
            run_dir = cache / "runs" / "r"
            meta = json.loads((run_dir / "one" / "meta.json").read_text(encoding="utf-8"))
            sessions_path = run_dir / "sessions.json"
            sessions = json.loads(sessions_path.read_text(encoding="utf-8")) if sessions_path.is_file() else {}
            return meta, sessions, log.read_text(encoding="utf-8")

    def test_a_finished_run_deletes_its_session_unless_it_is_kept(self) -> None:
        workers = (
            ("grok", GROK, "grok/xai/grok-4.7-build-fast", "xai", "sessions delete grok-1", "grok-1"),
            ("opencode", OPENCODE_LOGGED, "opencode/opencode/big-pickle", "opencode",
             "session delete --standalone ses-1", "ses-1"),
            ("pi", PI, "pi/ollama/deepseek-v4.1-flash:1214-cloud", "deepseek", "--no-session", "pi-1"),
            ("pichan", PI, "pichan/ollama/deepseek-v4.1-flash:1214-cloud", "deepseek", "--no-session", "pi-1"),
        )
        for name, body, route, vendor, delete, session in workers:
            with self.subTest(name):
                meta, sessions, log = self.run_worker(name, body, route, vendor)
                self.assertEqual("ok", meta["status"])
                self.assertIn(delete, log)
                self.assertTrue(meta["session_cleaned_up"])
                self.assertEqual({}, sessions)

                meta, sessions, log = self.run_worker(name, body, route, vendor, "--keep-session")
                self.assertNotIn(delete, log)
                self.assertFalse(meta["session_cleaned_up"])
                self.assertEqual(session, sessions["one"]["session_id"])

    def test_signed_out_grok_is_not_authenticated(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as raw:
            write_executable(Path(raw), "grok", GROK)
            os.environ["PATH"] = raw + os.pathsep + (self._path or "")
            os.environ["CALL_LOG"] = os.devnull
            os.environ["GROK_LOGIN"] = "You are not authenticated."
            self.addCleanup(os.environ.pop, "CALL_LOG", None)
            self.addCleanup(os.environ.pop, "GROK_LOGIN", None)
            self.assertIs(False, swarm.auth_status("grok", str(Path(raw) / "grok")))
            os.environ["GROK_LOGIN"] = "You are logged in with grok.com."
            self.assertIs(True, swarm.auth_status("grok", str(Path(raw) / "grok")))

    def test_new_opencode_is_usable(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as raw:
            bin_dir = Path(raw)
            write_executable(bin_dir, "opencode", OPENCODE_NEW)
            write_executable(bin_dir, "codex", CODEX)
            os.environ["PATH"] = str(bin_dir)
            payload = swarm.probe_agents(True)
        self.assertTrue(payload["heterogeneous"])
        self.assertIn("opencode", payload["usable_agents"])
        self.assertIn("codex", payload["usable_agents"])


if __name__ == "__main__":
    unittest.main()
