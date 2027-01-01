import type { LocalizedSkill } from "../i18n/content";

export const categoryOrder = [
  "mode",
  "understand",
  "design",
  "build",
  "verify",
  "ship",
  "delegate",
  "meta",
] as const;

export type SkillCategory = (typeof categoryOrder)[number];

export type SkillId =
  | "chann"
  | "how"
  | "why"
  | "research-brief"
  | "recall"
  | "catchup"
  | "diff-summary"
  | "plan-summary"
  | "diff-viewer"
  | "review-me"
  | "arena"
  | "extract-taste"
  | "dashboard-design"
  | "bug-hunt"
  | "gen-docs"
  | "unslop"
  | "effective-writing"
  | "no-comments"
  | "make-bot-ui"
  | "build-reinstall"
  | "interrogate"
  | "blast-radius"
  | "git-commit"
  | "git-merge"
  | "git-resolve-conflicts"
  | "git-cleanup"
  | "headver2"
  | "swarm"
  | "long-task"
  | "handoff"
  | "skill-forge"
  | "skill-audit"
  | "reflect"
  | "prune-instructions";

export interface SkillDefinition {
  id: SkillId;
  title: string;
  category: SkillCategory;
  /** Repository directory of the package that ships this skill. */
  packageDir: string;
  claudeSelector: string;
  codexSelector: string;
  aliases?: string[];
  tags: string[];
}

export const skillDefinitions = [
  {
    id: "chann",
    title: "Chann Mode",
    category: "mode",
    packageDir: "chann-mode",
    claudeSelector: "/chann",
    codexSelector: "$chann",
    tags: ["router", "playbook", "explicit selector", "evidence", "trace", "benchmark", "visual parity", "design reference", "eval", "pull request"],
  },
  {
    id: "how",
    title: "How",
    category: "understand",
    packageDir: "understand",
    claudeSelector: "/how",
    codexSelector: "$how",
    tags: ["understand", "code", "architecture", "citation"],
  },
  {
    id: "why",
    title: "Why",
    category: "understand",
    packageDir: "understand",
    claudeSelector: "/why",
    codexSelector: "$why",
    tags: ["understand", "history", "git", "decision"],
  },
  {
    id: "research-brief",
    title: "Research Brief",
    category: "understand",
    packageDir: "research-brief",
    claudeSelector: "/research-brief",
    codexSelector: "$research-brief",
    tags: ["research", "citation", "primary-source", "brief"],
  },
  {
    id: "recall",
    title: "Recall",
    category: "understand",
    packageDir: "recall",
    claudeSelector: "/recall",
    codexSelector: "$recall",
    tags: ["report", "history", "claude-code", "codex", "brief"],
  },
  {
    id: "catchup",
    title: "Catchup",
    category: "understand",
    packageDir: "recall",
    claudeSelector: "/catchup",
    codexSelector: "$catchup",
    tags: ["catch-up", "chat", "decision", "status"],
  },
  {
    id: "diff-summary",
    title: "Diff Summary",
    category: "understand",
    packageDir: "diff-summary",
    claudeSelector: "/diff-summary",
    codexSelector: "$diff-summary",
    tags: ["summary", "diff", "quiz", "html", "markdown"],
  },
  {
    id: "plan-summary",
    title: "Plan Summary",
    category: "understand",
    packageDir: "plan-summary",
    claudeSelector: "/plan-summary",
    codexSelector: "$plan-summary",
    tags: ["summary", "plan", "prd", "quiz", "bilingual"],
  },
  {
    id: "diff-viewer",
    title: "Diff Viewer",
    category: "understand",
    packageDir: "diff-summary",
    claudeSelector: "/diff-viewer",
    codexSelector: "$diff-viewer",
    tags: ["diff", "html", "viewer", "patch"],
  },
  {
    id: "review-me",
    title: "Review Me",
    category: "design",
    packageDir: "review-me",
    claudeSelector: "/review-me",
    codexSelector: "$review-me",
    tags: ["review", "decision", "design", "plan", "interview", "explicit selector"],
  },
  {
    id: "arena",
    title: "Arena",
    category: "design",
    packageDir: "swarm",
    claudeSelector: "/arena",
    codexSelector: "$arena",
    tags: ["design", "compare", "judge", "candidates"],
  },
  {
    id: "extract-taste",
    title: "Extract Taste",
    category: "design",
    packageDir: "extract-taste",
    claudeSelector: "/extract-taste",
    codexSelector: "$extract-taste",
    tags: ["design", "visual style", "design tokens", "screenshot", "canvas", "디자인 취향"],
  },
  {
    id: "dashboard-design",
    title: "Dashboard Design",
    category: "design",
    packageDir: "dashboard-design",
    claudeSelector: "/dashboard-design",
    codexSelector: "$dashboard-design",
    tags: ["dashboard", "admin panel", "ui", "metrics", "charts", "design tokens", "대시보드", "백오피스"],
  },
  {
    id: "bug-hunt",
    title: "Bug Hunt",
    category: "build",
    packageDir: "bug-hunt",
    claudeSelector: "/bug-hunt",
    codexSelector: "$bug-hunt",
    tags: ["debug", "root-cause", "flaky", "performance"],
  },
  {
    id: "gen-docs",
    title: "Generate Project Docs",
    category: "build",
    packageDir: "doc-skill",
    claudeSelector: "/gen-docs",
    codexSelector: "$gen-docs",
    tags: ["docs", "readme", "architecture", "usage", "translation"],
  },
  {
    id: "unslop",
    title: "Unslop",
    category: "build",
    packageDir: "unslop",
    claudeSelector: "/unslop",
    codexSelector: "$unslop",
    tags: ["writing", "korean", "english", "rewrite"],
  },
  {
    id: "effective-writing",
    title: "Effective Writing",
    category: "build",
    packageDir: "unslop",
    claudeSelector: "/effective-writing",
    codexSelector: "$effective-writing",
    tags: ["writing", "claims", "evidence", "draft", "korean", "english", "글쓰기"],
  },
  {
    id: "no-comments",
    title: "No Comments",
    category: "build",
    packageDir: "no-comments",
    claudeSelector: "/no-comments",
    codexSelector: "$no-comments",
    tags: ["comments", "cleanup", "lint", "types"],
  },
  {
    id: "make-bot-ui",
    title: "Make Bot UI",
    category: "build",
    packageDir: "make-bot-ui",
    claudeSelector: "/make-bot-ui",
    codexSelector: "$make-bot-ui",
    tags: ["ui", "webhook", "bot", "server"],
  },
  {
    id: "build-reinstall",
    title: "Build and Reinstall",
    category: "build",
    packageDir: "build-reinstall",
    claudeSelector: "/build-reinstall",
    codexSelector: "$build-reinstall",
    tags: ["build", "install", "reinstall", "local app", "cli", "verify", "sha256"],
  },
  {
    id: "interrogate",
    title: "Interrogate",
    category: "verify",
    packageDir: "interrogate",
    claudeSelector: "/interrogate",
    codexSelector: "$interrogate",
    tags: ["review", "security", "proof", "html", "pr"],
  },
  {
    id: "blast-radius",
    title: "Blast Radius",
    category: "verify",
    packageDir: "interrogate",
    claudeSelector: "/blast-radius",
    codexSelector: "$blast-radius",
    tags: ["impact", "safety", "risk", "merge"],
  },
  {
    id: "git-commit",
    title: "Git Commit",
    category: "ship",
    packageDir: "git-skill",
    claudeSelector: "/git-commit",
    codexSelector: "$git-commit",
    aliases: ["/gcr", "$gcr", "/gcpr", "$gcpr", "/gcprm", "$gcprm", "/gcprd", "$gcprd"],
    tags: ["git", "commit", "checkpoint", "push", "merge", "deploy", "rewrite"],
  },
  {
    id: "git-merge",
    title: "Git Merge",
    category: "ship",
    packageDir: "git-skill",
    claudeSelector: "/git-merge",
    codexSelector: "$git-merge",
    tags: ["git", "local merge", "branch", "safety"],
  },
  {
    id: "git-resolve-conflicts",
    title: "Git Resolve Conflicts",
    category: "ship",
    packageDir: "git-skill",
    claudeSelector: "/git-resolve-conflicts",
    codexSelector: "$git-resolve-conflicts",
    tags: ["git", "conflict", "merge", "rebase"],
  },
  {
    id: "git-cleanup",
    title: "Git Cleanup",
    category: "ship",
    packageDir: "git-skill",
    claudeSelector: "/git-cleanup",
    codexSelector: "$git-cleanup",
    tags: ["git", "branch", "worktree", "cleanup"],
  },
  {
    id: "headver2",
    title: "HeadVer2",
    category: "ship",
    packageDir: "headver2",
    claudeSelector: "/headver2",
    codexSelector: "$headver2",
    tags: ["version", "versioning", "release", "build number", "iso week", "headver"],
  },
  {
    id: "swarm",
    title: "Swarm",
    category: "delegate",
    packageDir: "swarm",
    claudeSelector: "/swarm",
    codexSelector: "$swarm",
    tags: ["subagent", "parallel", "model", "quota", "codex", "claude", "grok", "deepseek", "ollama"],
  },
  {
    id: "long-task",
    title: "Long Task",
    category: "delegate",
    packageDir: "long-task",
    claudeSelector: "/long-task",
    codexSelector: "$long-task",
    tags: ["orchestration", "milestone", "autonomous", "agent"],
  },
  {
    id: "handoff",
    title: "Handoff",
    category: "delegate",
    packageDir: "handoff",
    claudeSelector: "/handoff",
    codexSelector: "$handoff",
    tags: ["handoff", "frontend", "backend", "session", "resume"],
  },
  {
    id: "skill-forge",
    title: "Skill Forge",
    category: "meta",
    packageDir: "skill-forge",
    claudeSelector: "/skill-forge",
    codexSelector: "$skill-forge",
    tags: ["skill", "authoring", "contract", "catalog", "scaffold"],
  },
  {
    id: "skill-audit",
    title: "Skill Audit",
    category: "meta",
    packageDir: "skill-forge",
    claudeSelector: "/skill-audit",
    codexSelector: "$skill-audit",
    tags: ["skill", "audit", "contract", "lint", "ci"],
  },
  {
    id: "reflect",
    title: "Reflect",
    category: "meta",
    packageDir: "skill-forge",
    claudeSelector: "/reflect",
    codexSelector: "$reflect",
    tags: ["lessons", "session", "repo", "enforcement"],
  },
  {
    id: "prune-instructions",
    title: "Prune Instructions",
    category: "meta",
    packageDir: "skill-forge",
    claudeSelector: "/prune-instructions",
    codexSelector: "$prune-instructions",
    tags: ["instructions", "agents-md", "docs", "ablation", "eval", "lint", "context"],
  },
] as const satisfies readonly SkillDefinition[];

export function filterSkills(
  skills: LocalizedSkill[],
  query: string,
  filter: "all" | SkillCategory,
) {
  const normalizedQuery = query.trim().toLocaleLowerCase();
  return skills.filter((skill) => {
    const matchesFilter = filter === "all" || skill.category === filter;
    const haystack = [
      skill.id,
      skill.title,
      skill.summary,
      skill.whenToUse,
      skill.codexSelector,
      skill.claudeSelector,
      skill.example,
      ...(skill.aliases ?? []),
      ...skill.tags,
    ]
      .join(" ")
      .toLocaleLowerCase();
    return matchesFilter && (!normalizedQuery || haystack.includes(normalizedQuery));
  });
}
