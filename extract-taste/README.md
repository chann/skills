# extract-taste

[한국어](README.ko.md) · [Back to main](../README.md)

Turn a website, screenshot, app, image, or clip into design rules you can apply
to new work. The canvas at `taste/<style-name>/index.html` includes CSS tokens,
visual specimens, and an original example that puts the rules to work. It opens
offline and contains no identifying reference details or assets.

## Install

```bash
npx skills add -y -g chann/skills --skill extract-taste
npx skills add chann/skills --skill extract-taste
```

Use `/extract-taste [reference or request]` in Claude Code or
`$extract-taste [reference or request]` in Codex. You can also attach a
screenshot and ask “Extract the visual style of this screenshot” or
“이 사이트 디자인 스타일 추출해줘” without a selector.

To apply the result later, ask “Use the canvas at `taste/soft-grid/index.html`
to build a settings screen.”
