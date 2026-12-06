# extract-taste

[English](README.md) · [메인으로](../README.ko.md)

사이트, 스크린샷, 앱, 이미지, 영상에서 다른 화면에도 쓸 수 있는 디자인 규칙을
뽑습니다. `taste/<스타일 이름>/index.html`에 CSS 토큰과 시각 예시, 그리고
규칙을 새로운 용도에 적용한 예제를 담습니다. 캔버스는 오프라인에서 열리며
참고 자료를 식별할 수 있는 이름이나 원본 이미지는 담지 않습니다.

## 설치

```bash
npx skills add -y -g chann/skills --skill extract-taste
npx skills add chann/skills --skill extract-taste
```

Claude Code에서는 `/extract-taste [참고 자료 또는 요청]`, Codex에서는
`$extract-taste [참고 자료 또는 요청]`으로 실행합니다. 스크린샷을 붙이고
“디자인 취향 뽑아줘”라고 말하거나, 사이트를 주고 “이 사이트 디자인 스타일
추출해줘”라고 요청해도 됩니다.

나중에 “`taste/soft-grid/index.html`의 디자인 규칙을 써서 설정 화면을
만들어줘”라고 요청하면 캔버스의 스타일을 이어서 사용할 수 있습니다.
