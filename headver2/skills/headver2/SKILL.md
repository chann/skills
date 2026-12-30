---
name: headver2
description: Use when a project needs HeadVer2 versions ({head}.{yearweek}.{patch}, where patch restarts at 0 every ISO week), including "헤드버 적용해줘", "HeadVer2 붙여줘", "headatever를 headver2로 바꿔줘", "add HeadVer2", "migrate from Headatever", when a version has to be issued in a project that has a .headver2 file, including "버전 올려줘", "bump the version", when a version such as 1.2653.4 has to be read or explained, or for "/headver2" or "$headver2". Adds the version script, wires it into the build, moves a project over from another scheme without the new version sorting below the old one, and issues versions. For committing, tagging or pushing a release use git-commit.
---

# HeadVer2

`1.2653.4` is head 1, ISO week 53 of 2026, and the fifth version issued in that week.

## Rule

`{head}.{yearweek}.{patch}`

1. `head` is a whole number from 0. A person raises it. It never goes down.
2. `yearweek` is four digits: the last two of the ISO 8601 week-numbering year, then the two-digit ISO week. It changes on Monday at 00:00, not on 1 January. Friday 2027-01-01 is still `2653`, and Monday 2027-01-04 is `2701`.
3. `patch` is 0 for the first version issued in a `yearweek` and grows by 1 for each later version in the same `yearweek`. Only a new `yearweek` restarts it. Raising `head` does not.
4. A project uses one IANA time zone and records it. The time zone of the machine never counts, because the week would then change at a different moment on each machine.
5. A version is issued once. Skipping a number is fine. Repeating one is not, so when the clock is in an earlier week than the last issued version, stop.

What follows from the rule:

- Name a release by its whole version. `patch` alone, or "build 4", exists in every week.
- Compare versions by `head`, then `yearweek`, then `patch`, as integers. Do not compare them as text.
- The version is a valid SemVer number for the ISO years 2010 to 2099, but it says nothing about compatibility. Do not use it for a library whose users depend on SemVer ranges such as `^1.2.0`. Tell the user instead.

## Add it to a project

1. **Find what exists.** Find every place the project states its version, the command that builds or releases it, and the last version it released.
2. **Choose the head.** A version must sort above every version already released.
   - Nothing released yet: 0.
   - Headatever, `{head}.{yymmdd}.{patch}`: the last released head plus 1, always. See "Move from Headatever".
   - Any other scheme: the last released major plus 1, so `2.1.0` leads to head 3. A `0.x` project may stay on 0 only while its second number is below the current `yearweek`.
   - Already `{head}.{yearweek}.{number}`: keep the head, and put the last released version in `version=` after step 4, so a number used this week is not issued again.
3. **Choose the time zone.** Use the one the project already states. If it states none, use `Asia/Seoul` and say so in your report.
4. **Copy the script and create the state.** Run this at the project root. `SKILL_DIR` is the folder that holds this file. When the headver2 MCP server is connected, its `headver2_init` tool does the same.

   ```sh
   mkdir -p scripts
   cp "$SKILL_DIR/scripts/headver2.sh" scripts/
   sh scripts/headver2.sh init 3 Asia/Seoul
   ```

   It writes `.headver2`. Commit both files.

   ```text
   head=3
   timezone=Asia/Seoul
   version=
   ```
5. **Wire it in.** Replace the old version logic with the table below. Delete what it replaces.
6. **Check it.** `next` prints the coming version and changes nothing. The second command asks for the same moment next week and must end in `.0`.

   ```sh
   sh scripts/headver2.sh next
   HEADVER2_NOW=$(($(date +%s) + 604800)) sh scripts/headver2.sh next
   ```

   Then run the release command, or its version step, on a scratch copy of the project, and read the version back from what it produced. Do not run `bump` in the project only to test it.
7. **Tell the next person.** Where the project documents its release, write that `sh scripts/headver2.sh bump` issues a version and that `head` is raised in `.headver2`.

## Move from Headatever

Headatever puts a six-digit date in the middle, and HeadVer2 a four-digit week. `0.2653.0` therefore sorts below `0.261230.2`, and an updater, a package manager or a store would treat it as a downgrade. Raising the head once fixes the order: `1.2653.0`.

1. Set `head=` to the last released head plus 1 and leave `version=` empty. Tell the user why the head went up.
2. Find everything that expects six digits: `yymmdd`, `\d{6}`, a check that the middle is a real date, tag patterns in release scripts and pipelines, tests, and documents. Change what validates new versions. Keep what reads old tags and old releases, because those stay in the old form.
3. Check that the versions people already installed accept the new number. An updater inside a shipped app runs its old code, so read the comparison in the released source, not only in the new one.
4. Remove the Headatever script and every instruction to use it. Records of past work, such as finished plans and release notes, stay as they are.

| Headatever | HeadVer2 |
|---|---|
| `show` | `current` |
| `patch --dry-run` | `next` |
| `patch --no-git` | `bump` |
| `patch`, which also commits and tags | `bump`, then the project's own commit and tag |
| `major` | raise `head=` in `.headver2`, then `bump` |
| `date`, `set` | nothing. The clock and `head=` decide the version |

## Wire it into a build

Issue once per release, before the build: `bump` prints the new version. Everything else reads that version with `current`. A build must not call `bump` on its own, or every local build uses up a number.

| Project | Where the version goes |
|---|---|
| npm | `npm version --no-git-tag-version "$(sh scripts/headver2.sh bump)"` |
| Xcode | `MARKETING_VERSION` and `CURRENT_PROJECT_VERSION` both get the whole version |
| Android | `versionName` gets the whole version, `versionCode` gets `yearweek * 100000 + patch` |
| Anything with a version file | write the output of `bump` into it in the release command |
| Nothing but an artifact or image name | use `$(sh scripts/headver2.sh current)` |

Commit `.headver2` together with the files that carry the version. If the project tags releases, tag the whole version, such as `v1.2653.4`. Do not take `patch` from a CI run number.

App stores need a build number that only grows, and `patch` alone does not. These do:

- **Apple** accepts up to three integers in `CFBundleVersion`, so the whole version works there as well as in `CFBundleShortVersionString`.
- **Google Play** takes one integer up to 2100000000. `1.2653.4` becomes `265300004`, and `head` is left out because `yearweek` already grows. If the last published `versionCode` is higher than the result, keep the project's own counter for `versionCode`. A published `versionCode` can never go down again, so tell the user about the jump before the first release.

## Day to day

| Task | Do |
|---|---|
| Issue a version | `sh scripts/headver2.sh bump` |
| See the last issued version | `sh scripts/headver2.sh current` |
| See the coming version | `sh scripts/headver2.sh next` |
| Raise the head | edit `head=` in `.headver2`, then `bump` |
| Resolve a merge conflict in `.headver2` | keep the higher `version=`, then `bump` for the branch that has not released |
| `the clock is in week ...` | fix the clock. Do not lower `version=` |
| `cannot create .../.headver2.lock` | wait for the other bump. If none is running, delete the file |

## Write it in another language

The script needs a POSIX shell with `date`, as on macOS and Linux. Where that is missing, implement the rule and make these cases pass. Use a library that knows ISO 8601 weeks, and format the ISO week-numbering year, not the calendar year.

| head | last issued | moment | time zone | next |
|---|---|---|---|---|
| 0 | none | 2026-12-30T12:00:00+09:00 | Asia/Seoul | `0.2653.0` |
| 0 | `0.2653.9` | 2026-12-30T12:00:00+09:00 | Asia/Seoul | `0.2653.10` |
| 0 | `0.2652.4` | 2026-12-27T23:59:59+09:00 | Asia/Seoul | `0.2652.5` |
| 0 | `0.2652.4` | 2026-12-28T00:00:00+09:00 | Asia/Seoul | `0.2653.0` |
| 0 | `0.2653.4` | 2027-01-01T00:00:00+09:00 | Asia/Seoul | `0.2653.5` |
| 0 | `0.2653.4` | 2027-01-04T00:00:00+09:00 | Asia/Seoul | `0.2701.0` |
| 0 | `0.2653.4` | 2027-01-04T00:00:00+09:00 | UTC | `0.2653.5` |
| 0 | none | 2018-12-31T12:00:00+09:00 | Asia/Seoul | `0.1901.0` |
| 2 | `1.2653.4` | 2026-12-30T12:00:00+09:00 | Asia/Seoul | `2.2653.5` |
| 1 | `2.2653.4` | 2026-12-30T12:00:00+09:00 | Asia/Seoul | refuse |
| 0 | `0.2701.0` | 2026-12-30T12:00:00+09:00 | Asia/Seoul | refuse |
