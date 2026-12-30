---
description: Version a project with HeadVer2 - add it, move over from another scheme, issue the next version, or explain one.
argument-hint: "[request]"
---

Use the **headver2** skill for HeadVer2 versions, `{head}.{yearweek}.{patch}`.

Input:
- Use `$ARGUMENTS` as the request when it is non-empty.
- Otherwise use the request already under discussion. With none, read
  `.headver2` in the current project and offer the next step.

The version must sort above every version already released, so choose the head
by the skill's table and never lower it. Record one IANA time zone. Run `bump`
once per release, before the build, and only try release steps on a scratch
copy. Refuse a library whose users depend on SemVer ranges. Committing, tagging,
and pushing a release belong to `git-commit`.
