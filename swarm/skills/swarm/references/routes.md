# Routes, models, and quota

A route id is `agent/provider/model`. Agents are `codex`, `claude-code`,
`opencode`, `antigravity`, `grok`, `pi`, and `pichan`. Provider and model come
from the CLI that is actually logged in, or from Ollama for provider `ollama`.
The same model on two agents is two routes. Their quota buckets differ, except
that every `ollama` route draws on the one Ollama account.

Run `probe --check-auth` first. Then collect models and quota with the commands
below. Save each transcript to a file and point `quota_source` at it. If the
command fails, the output is empty, or the shape does not match, set
`quota_note` to the literal `unknown`. A number that is not in that file will
be rejected.

Do not call provider HTTP APIs with tokens taken from CLI auth files. Do not
print those files. Do not write them into the cache.

## Codex

Models and the weekly bucket come from `codex app-server` over stdin, as
JSON-RPC: `initialize`, then `initialized`, then `model/list`, then
`account/rateLimits/read`. `model/list` returns `result.data[].id`. The rate
limit payload's `primary.usedPercent` and `primary.resetsAt` are the quota
facts. `codex debug models` is an acceptable model list when the app-server
schema has changed. If both fail, models stay unknown and the only legal route
is one the user named.

## Claude Code

Zero-token model discovery is one initialize control request:

```bash
printf '%s\n' '{"type":"control_request","request_id":"init","request":{"subtype":"initialize"}}' \
  | claude --print --input-format stream-json --output-format stream-json \
      --verbose --no-session-persistence
```

`--verbose` is required with `stream-json`. Read `models[].resolvedModel` from
the control response. Drop the commands, skills, and agents arrays before
saving any of that output.

Quota:

```bash
claude -p "/usage" --output-format json --no-session-persistence
```

Pass the `.result` text through:

```bash
python3 <skill-dir>/scripts/swarm.py parse-usage --agent claude-code --file <usage.txt>
```

`status: unknown` means no usable line was found. Do not treat that as 0%.
A Fable weekly bucket at 100% removes Fable routes only. Other Claude models
stay eligible while their own bucket has room.

## OpenCode

`opencode models` lists authenticated models. There is no single quota command.
Start each provider bucket as `unknown`. After a run fails with HTTP 429 or an
exhausted-quota message on stderr, record that observation in the next plan's
`quota_note` and keep the stderr path as `quota_source`. Exhausting one
provider does not exhaust the others.

## Antigravity

`agy models` lists the models on that subscription. Infer the vendor from the
model id when the CLI does not print one: Claude ids are `anthropic`, Gemini
ids are `google`, GPT ids are `openai`. Quota that `agy` does not print is
`unknown`.

## Grok Build

`grok models` lists the ids this login can run. Take the id from that list, not
from the name the user typed: "Grok 4.7 fast" is `grok-4.7-build-fast`. The
provider and the vendor are both `xai`. `grok usage` prints the plan limit only
through Grok's background service; when it prints an error, the quota is
`unknown`.

## Pi and pichan

`pi --list-models` and `pichan --list-models` print one `provider model` row
per model the agent can call. The route is `<agent>/<provider>/<model>` from
that row. pichan is Pi with the pichan extension and its own settings in
`~/.pichan/agent`, so its logins and models are separate from Pi's.

## Ollama

The local Ollama daemon serves its own models and forwards `-cloud` models,
such as `deepseek-v4.1-flash:1214-cloud`, to the account signed in with
`ollama signin`. Four agents reach it. The provider is `ollama` and the model
is the Ollama tag on all four:

| Route | How the helper reaches the daemon |
|---|---|
| `claude-code/ollama/<tag>` | Points Claude Code's API and every model slot at the daemon, as `ollama launch claude` does. No Claude login is needed. |
| `codex/ollama/<tag>` | `codex exec --oss --local-provider ollama` with the model entry `ollama launch codex` writes, built from `ollama show`; without one, Codex stalls on an Ollama model it does not know. No ChatGPT login is needed. Codex pulls a cloud tag's stub into `ollama list` on first use. |
| `pi/ollama/<tag>` | The `ollama` provider in `~/.pi/agent/models.json`. |
| `pichan/ollama/<tag>` | pichan's own `ollama` provider. The tag must also be in `~/.pichan/agent/models.json`, because pichan picks the model before it reads the daemon's list. |

Claude Code, Codex, and pichan reach the daemon at `OLLAMA_HOST`, or
`127.0.0.1:11434` when that is unset. Pi uses the `baseUrl` in its
`models.json`. A tag with a date, such as `:1214-cloud`, pins that build,
while `:cloud` moves to the newest one. Take the tag from https://ollama.com/library/<model>/tags or
`ollama list`, not from the name the user typed: "딥시크 1214" is
`deepseek-v4.1-flash:1214-cloud`.

Pi and pichan offer only the tags their `models.json` names, and Pi checks
that each entry has an `api` and a `baseUrl`. The entry is the same in both
files:

```json
{"providers": {"ollama": {"baseUrl": "http://localhost:11434/v1",
  "api": "openai-completions", "apiKey": "ollama",
  "models": [{"id": "deepseek-v4.1-flash:1214-cloud"}]}}}
```

When the user names a tag that is missing, report the entry to add instead of
editing the file.

The vendor is the model's maker, read from the tag: `deepseek` for
`deepseek-v4.1-flash:1214-cloud` on any of the four agents. The helper fills it
in when the step sets none.

Ollama prints no quota. It answers HTTP 402 ("Add usage credits or subscribe")
when the account has no credits or plan left, and the helper records `quota`
on all four agents. The credits belong to the Ollama account, so after a 402 a
fallback to the same tag on another agent fails the same way.

## What gets stored

`probe.json` stores the binary path, version, usable flag, and `auth_ok`.
It does not store the auth status email, org, or token. Quota transcripts may
contain account percentages. They must not contain secrets. The helper redacts
values that follow `api_key`, `access_token`, `authorization`, `bearer`, or a
`sk-` token before it writes a file.
