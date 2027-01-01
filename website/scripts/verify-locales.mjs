import { readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import ts from "typescript";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const requiredLocales = ["ko", "en", "jp", "cn"];
const requiredSkillFields = ["summary", "whenToUse", "result", "example"];
// Examples that are only a selector with arguments read the same in every locale.
const argumentOnlyExamples = new Set([
  "build-reinstall",
  "catchup",
  "diff-summary",
  "diff-viewer",
  "effective-writing",
  "gen-docs",
  "git-cleanup",
  "git-commit",
  "git-merge",
  "git-resolve-conflicts",
  "interrogate",
  "plan-summary",
  "reflect",
  "prune-instructions",
  "skill-audit",
  "unslop",
]);
const localeScript = { ko: /[가-힣]/, jp: /[ぁ-ゖァ-ヺ]/, cn: /[一-鿿]/ };

function keyPaths(value, prefix = "") {
  if (Array.isArray(value)) {
    return value.flatMap((item, index) => keyPaths(item, `${prefix}[${index}]`));
  }
  if (value && typeof value === "object") {
    return Object.entries(value).flatMap(([key, item]) =>
      keyPaths(item, prefix ? `${prefix}.${key}` : key),
    );
  }
  return [prefix];
}

function requireNonEmptyStrings(value, locale) {
  for (const key of keyPaths(value)) {
    const item = key
      .replace(/\[(\d+)\]/g, ".$1")
      .split(".")
      .reduce((current, segment) => current?.[segment], value);
    if (typeof item === "string" && item.trim() === "") {
      throw new Error(`${locale}: empty localized string at ${key}`);
    }
  }
}

const skillsSource = await readFile(path.join(root, "src", "data", "skills.ts"), "utf8");
// Load the browser's catalog and filter on Node versions without native TypeScript imports.
const skillsModule = ts.transpileModule(skillsSource, {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ESNext },
}).outputText;
const { skillDefinitions, filterSkills } = await import(
  `data:text/javascript;base64,${Buffer.from(skillsModule).toString("base64")}`
);
const canonicalIds = skillDefinitions.map(({ id }) => id);

if (canonicalIds.length !== 34 || new Set(canonicalIds).size !== 34) {
  throw new Error(`Expected 34 unique canonical skill IDs, found ${canonicalIds.length}.`);
}

const localizedContent = Object.fromEntries(
  await Promise.all(
    requiredLocales.map(async (locale) => {
      const file = path.join(root, "src", "i18n", "content", `${locale}.json`);
      return [locale, JSON.parse(await readFile(file, "utf8"))];
    }),
  ),
);
const localeShapePaths = (content) =>
  keyPaths(content)
    .filter((key) => !/^benefits\.title\[\d+\]$/.test(key))
    .sort();
const koreanKeyPaths = localeShapePaths(localizedContent.ko);

for (const locale of requiredLocales) {
  const content = localizedContent[locale];
  requireNonEmptyStrings(content, locale);

  const localeKeyPaths = localeShapePaths(content);
  if (JSON.stringify(localeKeyPaths) !== JSON.stringify(koreanKeyPaths)) {
    const missing = koreanKeyPaths.filter((key) => !localeKeyPaths.includes(key));
    const extra = localeKeyPaths.filter((key) => !koreanKeyPaths.includes(key));
    throw new Error(
      `${locale}: locale keys differ (missing: ${missing.join(", ") || "none"}; extra: ${extra.join(", ") || "none"}).`,
    );
  }

  if (locale !== "ko" && /[가-힣]/.test(JSON.stringify(content))) {
    throw new Error(`${locale}: untranslated Korean text remains.`);
  }

  const localizedIds = Object.keys(content.skills ?? {});
  const missing = canonicalIds.filter((id) => !localizedIds.includes(id));
  const extra = localizedIds.filter((id) => !canonicalIds.includes(id));
  if (localizedIds.length !== 34 || missing.length || extra.length) {
    throw new Error(
      `${locale}: skill IDs differ (missing: ${missing.join(", ") || "none"}; extra: ${extra.join(", ") || "none"}).`,
    );
  }

  for (const id of canonicalIds) {
    for (const field of requiredSkillFields) {
      if (typeof content.skills[id]?.[field] !== "string" || !content.skills[id][field].trim()) {
        throw new Error(`${locale}: ${id}.${field} must be a non-empty string.`);
      }
    }

    const example = content.skills[id].example;
    if (example !== `$${id}` && !example.startsWith(`$${id} `)) {
      throw new Error(`${locale}: ${id}.example must start with $${id}.`);
    }
    const englishExample = localizedContent.en.skills[id].example;
    if (argumentOnlyExamples.has(id)) {
      if (example !== englishExample) {
        throw new Error(`${locale}: ${id}.example is argument-only and must match English.`);
      }
    } else if (locale !== "en" && !localeScript[locale].test(example)) {
      throw new Error(`${locale}: ${id}.example is not translated.`);
    }
  }

  const request = content.productPreview?.request ?? "";
  if (!request.startsWith("$chann ") || (locale !== "en" && !localeScript[locale].test(request))) {
    throw new Error(`${locale}: productPreview.request must be a translated $chann request.`);
  }

  const expectedLengths = [
    ["hero.headline", content.hero?.headline, 2],
    ["benefits.title", content.benefits?.title, locale === "ko" ? 3 : 2],
    ["benefits.items", content.benefits?.items, 3],
    ["tagline.lines", content.tagline?.lines, 2],
    ["workflow.steps", content.workflow?.steps, 3],
    ["productPreview.proof", content.productPreview?.proof, 3],
    ["faq.items", content.faq?.items, 10],
  ];
  for (const [field, items, length] of expectedLengths) {
    if (!Array.isArray(items) || items.length !== length) {
      throw new Error(`${locale}: ${field} must contain exactly ${length} items.`);
    }
  }
}

const koreanSkills = skillDefinitions.map((definition) => ({
  ...definition,
  ...localizedContent.ko.skills[definition.id],
}));
const koreanSearchCases = [
  ["코드 리뷰", "interrogate"],
  ["변경사항 요약", "diff-summary"],
  ["빌드하고 다시 설치", "build-reinstall"],
  ["README 갱신", "gen-docs"],
  ["온보딩 문서", "gen-docs"],
  ["diff를 HTML로", "diff-viewer"],
  ["머지 충돌", "git-resolve-conflicts"],
  ["이 프로젝트 처음부터 끝까지", "long-task"],
  ["영향 범위", "blast-radius"],
  ["원본 패치", "diff-viewer"],
  ["근거 없는 주장", "effective-writing"],
  ["관리자 화면", "dashboard-design"],
];
const searchFailures = koreanSearchCases.flatMap(([query, expectedId]) => {
  const matches = filterSkills(koreanSkills, query, "all").map(({ id }) => id);
  return matches[0] === expectedId && matches.length === 1
    ? []
    : [`${query}: expected ${expectedId}, got ${matches.join(", ") || "no results"}`];
});
if (searchFailures.length) {
  throw new Error(searchFailures.join("\n"));
}
console.log(`Korean catalog search verified for ${koreanSearchCases.length} queries.`);

const switcherSource = await readFile(
  path.join(root, "src", "components", "LanguageSwitcher.tsx"),
  "utf8",
);
for (const snippet of [
  "aria-expanded",
  "aria-controls",
  "aria-current",
  'event.key !== "Escape"',
  "triggerRef.current?.focus()",
  "localeHref(targetLocale, hash)",
]) {
  if (!switcherSource.includes(snippet)) {
    throw new Error(`Language switcher is missing ${snippet}.`);
  }
}

const localeSource = await readFile(path.join(root, "src", "i18n", "locales.ts"), "utf8");
for (const label of ["한국어 (KO)", "English (EN)", "日本語 (JP)", "简体中文 (CN)"]) {
  if (!localeSource.includes(label)) throw new Error(`Locale registry is missing ${label}.`);
}

const notFoundSource = await readFile(path.join(root, "public", "404.html"), "utf8");
for (const locale of requiredLocales) {
  if (!notFoundSource.includes(`${locale}: {`)) {
    throw new Error(`404 page is missing the ${locale} dictionary.`);
  }
}
for (const forbidden of ["location.replace", "location.assign", "location.href ="]) {
  if (notFoundSource.includes(forbidden)) {
    throw new Error(`404 page must not redirect with ${forbidden}.`);
  }
}

console.log(`Localized content verified for ${requiredLocales.join(", ")}.`);
