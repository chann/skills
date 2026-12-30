# headver2

[English](README.md) · [← 메인으로](../README.ko.md)

프로젝트 버전을 `{head}.{yearweek}.{patch}` 형식으로 매깁니다. `1.2653.4`는
head 1, 2026년 ISO 53주, 그 주에 다섯 번째로 발급한 버전입니다. `patch`는 ISO
주가 바뀔 때마다 0부터 다시 시작하고, `head`는 사람이 올립니다. 스킬은 버전
스크립트를 넣어 빌드에 연결하고, 다른 버전 체계를 쓰던 프로젝트를 새 버전이
이전 버전보다 낮게 정렬되지 않도록 옮기고, 버전을 발급합니다.

## 설치

전역 설치:

```bash
npx skills add -y -g chann/skills --skill headver2
```

현재 프로젝트에 설치:

```bash
npx skills add chann/skills --skill headver2
```

## 사용법

| Claude Code | Codex | 동작 |
| --- | --- | --- |
| `/headver2 [요청]` | `$headver2 [요청]` | 프로젝트에 HeadVer2를 적용하거나, 옮겨 오거나, 다음 버전을 발급하거나, 버전을 설명 |

“헤드버 적용해줘”처럼 말로 요청해도 되고, `.headver2` 파일이 있는 프로젝트에서
“버전 올려줘”라고 해도 됩니다.

## 스크립트

`scripts/headver2.sh`는 POSIX 셸과 `date`만 있으면 됩니다. 상태는 현재
디렉터리의 `.headver2`에 둡니다.

| 명령 | 결과 |
| --- | --- |
| `sh scripts/headver2.sh init 0 Asia/Seoul` | head와 시간대를 정해 `.headver2` 생성 |
| `sh scripts/headver2.sh next` | 다음 버전을 출력하고 아무것도 바꾸지 않음 |
| `sh scripts/headver2.sh bump` | 버전을 발급하고 기록 |
| `sh scripts/headver2.sh current` | 마지막으로 발급한 버전 출력 |

## head 정하기

새 버전은 이미 릴리스한 모든 버전보다 높게 정렬되어야 합니다. 릴리스한 적이
없으면 0에서 시작합니다. `{head}.{yymmdd}.{patch}`로 릴리스하던 프로젝트는
마지막으로 릴리스한 head에 1을 더합니다. 네 자리 주는 여섯 자리 날짜보다 낮게
정렬되기 때문입니다. 그 밖의 체계는 마지막으로 릴리스한 major에 1을 더하며,
번호를 유지해도 되는 두 가지 경우는 스킬 본문에 있습니다.

## 제약

- 버전은 호환성을 말해 주지 않습니다. 사용자가 `^1.2.0` 같은 SemVer 범위에
  의존하는 라이브러리에는 쓰지 않습니다.
- 한 버전은 한 번만 발급합니다. 시계가 마지막으로 발급한 버전보다 이전 주를
  가리키면 스크립트가 멈춥니다.
- 릴리스 커밋, 태그, 푸시는 `git-commit`이 맡습니다.

## 패키지 구조

```text
headver2/
├── .claude-plugin/plugin.json
├── commands/headver2.md
├── skills/headver2/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── evals/evals.json
│   └── scripts/headver2.sh
├── README.md
└── README.ko.md
```

## 요구 사항

- 스킬을 지원하는 에이전트 플랫폼
- macOS나 Linux처럼 `date`와 시스템 시간대 데이터베이스가 있는 POSIX 셸

## 라이선스

MIT
