"""Pre-Deployment analysis feature.

Deterministic diagnostics ALWAYS run (no LLM required):
  - Security grep for hardcoded secrets + env hygiene
  - Code sanity + deployment readiness (Dockerfile, CI, /health, logging,
    rate limit, lint, versioning, config loader)
  - Code-smell counts (TODO, print, bare except, hardcoded URLs...)

LLM review is OPTIONAL and appended if `use_llm=True` and provider configured.
"""
from __future__ import annotations

import re
from pathlib import Path

from app.services import github_service, llm_service
from app.services.diagnostics import run_code_sanity, scan_secrets_and_env

SKILL_PATH = Path(__file__).resolve().parent.parent / "skills" / "predeployment.md"

# Source-code extensions we fetch bulk for grep scans
CODE_EXTS = (".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".java", ".rb", ".rs")
CONFIG_FILES = (
    "README.md", "requirements.txt", "pyproject.toml", "package.json",
    "Dockerfile", "docker-compose.yml", ".env.example", ".gitignore",
    "tsconfig.json", ".eslintrc", ".prettierrc", "ruff.toml", ".ruff.toml",
)


def _load_skill() -> str:
    return SKILL_PATH.read_text(encoding="utf-8")


def _gather(owner: str, repo: str, branch: str, token: str | None, max_code_files: int = 80) -> tuple[list[str], dict[str, str]]:
    paths = github_service.list_tree(owner, repo, branch, token)
    wanted: list[str] = []
    # config/manifest files (exact basenames)
    for p in paths:
        base = p.split("/")[-1]
        if base in CONFIG_FILES or p.endswith(".github/workflows") or "/workflows/" in p:
            wanted.append(p)
    # code files, bounded
    code_paths = [p for p in paths if p.endswith(CODE_EXTS)][:max_code_files]
    wanted.extend(code_paths)
    # dedupe preserve order
    seen, final = set(), []
    for p in wanted:
        if p not in seen:
            seen.add(p); final.append(p)
    files = github_service.fetch_many(owner, repo, final, branch, token)
    return paths, files


def _deterministic_report(owner: str, repo: str, branch: str, paths: list[str], files: dict[str, str]) -> tuple[str, str]:
    sec = scan_secrets_and_env(files, paths)
    sanity = run_code_sanity(files, paths)

    # GO/NO-GO: blockers = any secret hit OR health check missing OR .env committed
    blockers = []
    if sec.secret_hits:
        blockers.append(f"{len(sec.secret_hits)} hardcoded-secret candidate(s)")
    if sec.env_committed:
        blockers.append("`.env` committed to repo")
    if not sec.gitignore_has_env:
        blockers.append("`.env` not in `.gitignore`")
    for c in sanity.checks:
        if not c.passed and c.name in {"Health check endpoint", "Dockerfile", "CI/CD workflow", ".env.example provided"}:
            blockers.append(f"missing: {c.name}")

    verdict = "🟢 GO" if not blockers else "🔴 NO-GO"
    overall_score = max(0.0, 10.0 - 1.0 * len(blockers) - 0.2 * (sanity.total - sanity.passed))

    header = [
        f"**Score:** {overall_score:.1f}/10",
        f"## Pre-Deployment Report — `{owner}/{repo}@{branch}`",
        f"**Verdict:** {verdict}",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Sanity checks passed | `{sanity.passed}/{sanity.total}` ({sanity.score_pct:.1f}%) |",
        f"| Hardcoded secret candidates | **{len(sec.secret_hits)}** |",
        f"| `.gitignore` excludes `.env` | {'✅' if sec.gitignore_has_env else '❌'} |",
        f"| `.env` committed | {'❌' if sec.env_committed else '✅'} |",
        f"| Blockers | **{len(blockers)}** |",
        "",
    ]
    if blockers:
        header.append("**🛑 Blockers:**")
        for b in blockers:
            header.append(f"- {b}")
        header.append("")

    body = "\n".join(header) + "\n" + "\n\n".join([
        sec.to_markdown(),
        sanity.to_markdown(),
    ])
    summary = f"{verdict} — sanity {sanity.passed}/{sanity.total}, secrets {len(sec.secret_hits)}, blockers {len(blockers)}."
    return body, summary


def _llm_section(prompt: str) -> str:
    return "\n\n---\n\n## 🤖 LLM Deep Review\n\n" + llm_service.complete(prompt)


def analyze_branch(owner: str, repo: str, branch: str, token: str | None, use_llm: bool = False) -> dict:
    paths, files = _gather(owner, repo, branch, token)
    report_md, summary = _deterministic_report(owner, repo, branch, paths, files)

    if use_llm:
        snapshot = github_service.fetch_branch_tree(owner, repo, branch, token)
        snap_str = "".join(f"\n### FILE: {f.path}\n```\n{f.content}\n```\n" for f in snapshot)
        prompt = f"""You are the production gatekeeper. Deterministic checks already ran — do NOT repeat them. Focus on nuanced risks.

# RUBRIC
{_load_skill()}

# TARGET
{owner}/{repo}@{branch}

# FILE SAMPLES
{snap_str}

# TASK
- AI guardrails (if agentic)
- Performance / cost hotspots
- Testing coverage gaps (what's missing)
- Observability gaps (metrics / alerts)
- Prioritized blockers vs nice-to-haves (file paths)
"""
        report_md += _llm_section(prompt)

    return {"report_md": report_md, "summary": summary, "score": _extract_score(report_md)}


def analyze_pr(owner: str, repo: str, pr_number: int, token: str | None, use_llm: bool = False) -> dict:
    pr = github_service.fetch_pr_diff(owner, repo, pr_number, token)
    diff_files = {f["filename"]: f["patch"] or "" for f in pr["files"]}

    sec = scan_secrets_and_env(diff_files, list(diff_files.keys()))
    sanity = run_code_sanity(diff_files, list(diff_files.keys()))

    blockers = []
    if sec.secret_hits:
        blockers.append(f"{len(sec.secret_hits)} potential secret in diff")

    verdict = "🟢 GO" if not blockers else "🔴 NO-GO"
    score = 8.0 - len(blockers) * 2
    header = [
        f"**Score:** {max(score,0):.1f}/10",
        f"## Pre-Deployment PR Review — `{owner}/{repo}` PR #{pr['number']}",
        f"**Title:** {pr['title']}",
        f"**Flow:** `{pr['head']}` → `{pr['base']}` — {verdict}",
        "",
        f"- Files changed: **{len(pr['files'])}**",
        f"- Blockers: **{len(blockers)}**",
        "",
    ]
    if blockers:
        header.append("**🛑 Blockers:**")
        for b in blockers:
            header.append(f"- {b}")
        header.append("")

    body = "\n".join(header) + "\n" + "\n\n".join([
        sec.to_markdown(),
        sanity.to_markdown(),
    ])
    summary = f"{verdict} — PR#{pr['number']} {pr['title']}: blockers {len(blockers)}."

    if use_llm:
        diff_block = "\n\n".join(
            f"### {f['filename']} ({f['status']}, +{f['additions']}/-{f['deletions']})\n```diff\n{f['patch']}\n```"
            for f in pr["files"]
        )
        prompt = f"""Pre-Deployment gatekeeper review of a PR. Deterministic checks already ran.

# RUBRIC
{_load_skill()}

# PR
{owner}/{repo} PR#{pr['number']} — {pr['title']}
{pr['base']} <- {pr['head']}

{pr['body']}

# DIFFS
{diff_block}

# TASK
- Security regressions
- New-endpoint validation / rate-limit / error handling
- Tests gaps
- Observability for new code
- Blockers list (file + fix)
"""
        body += _llm_section(prompt)

    return {"report_md": body, "summary": summary, "score": _extract_score(body)}


def _extract_score(md: str) -> str:
    m = re.search(r"Score:\**\s*(\d+(?:\.\d+)?\s*/\s*10)", md)
    return m.group(1) if m else ""
