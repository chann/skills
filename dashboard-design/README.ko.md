# dashboard-design

[English](README.md) · [← 메인으로](../README.ko.md)

지표, 차트, 표, 상태를 한 화면에 모으는 화면을 만들거나 고칩니다. 화면에 무엇이
있어야 하고 각 값이 어디서 오는지부터 적은 뒤 순서, 여백, 글자, 색, 차트, 상태
화면 순으로 만듭니다. 마지막에는 빠지거나 지어낸 값이 없는지 확인합니다.

## 설치

전역 설치:

```bash
npx skills add -y -g chann/skills --skill dashboard-design
```

현재 프로젝트에 설치:

```bash
npx skills add chann/skills --skill dashboard-design
```

## 사용법

| Claude Code | Codex | 동작 |
| --- | --- | --- |
| `/dashboard-design [요청]` | `$dashboard-design [요청]` | 데이터 화면을 새로 만들거나 코드, HTML, 스크린샷을 바탕으로 다시 디자인 |

“관리자 페이지 만들어줘”, “매출이랑 주문 현황을 한 화면에서 보고 싶어”처럼
대시보드라는 말이 없는 요청에도 자동으로 실행됩니다. `chann`도 같은 작업을 맡으면
이 스킬을 불러옵니다.

## 결과물

- 프로젝트의 프레임워크와 컴포넌트로 만든 화면
- 핵심 값마다 확인한 출처. 뒷받침할 데이터가 없는 지표는 화면에서 빼고 답변에
  적습니다.
- 다시 디자인한 경우 무엇을 왜 바꿨는지, 그리고 뺀 항목 전부
- 값, 360~1440px 너비, 테마, 대비, 키보드 조작을 확인한 결과

제품에 디자인 시스템이 있으면 그 모양을 따릅니다. 없으면 밝은 테마와 어두운 테마
값을 함께 담은 `assets/dashboard.css`를 씁니다.

## 바꾸기 전후 비교

```bash
python3 scripts/compare_content.py before.html after.html
```

렌더링한 두 페이지 중 한쪽에만 있는 단어, 숫자, 링크, 필드 이름, 테스트 ID를
보여 줍니다. 종료 코드 0은 차이 없음, 1은 고치거나 설명할 차이가 있음, 2는 파일을
쓸 수 없음입니다. 숫자가 어느 이름표에 붙은 값인지는 알 수 없으므로, 스킬이 목록과
하나씩 다시 대조합니다.

## 제약

- 마케팅 페이지나 입력 양식 하나짜리 화면은 다루지 않습니다.
- 데이터를 고치지 않습니다. 이상해 보이는 값은 그대로 두고 알려 줍니다.
- 브라우저가 없으면 화면 확인 결과를 `INCONCLUSIVE`로 적습니다.

## 패키지 구조

```text
dashboard-design/
├── .claude-plugin/plugin.json
├── commands/dashboard-design.md
├── skills/dashboard-design/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── assets/dashboard.css
│   ├── evals/evals.json
│   ├── references/screen-parts.md
│   └── scripts/compare_content.py
├── README.md
└── README.ko.md
```

## 요구 사항

- 스킬을 지원하는 에이전트 플랫폼
- 비교 스크립트용 Python 3.10 이상. 표준 라이브러리만 사용
- 화면 확인용으로 에이전트가 조작할 수 있는 브라우저

## 라이선스

MIT
