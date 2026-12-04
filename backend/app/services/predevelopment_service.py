"""Pre-Development analysis feature.

Deterministic diagnostics ALWAYS run (no LLM required):
  - Folder-structure similarity vs PREDEVELOPMENT-SKILL templates (§3)
  - Tech-stack alignment (§5)
  - Env + .gitignore hygiene (§8-9)

LLM review is OPTIONAL and appended if `use_llm=True` and a provider is
configured; otherwise the report stands on its own.
"""
from __future__ import annotations

import re
from pathlib import Path

from app.services import github_service, llm_service
from app.services.diagnostics import check_structure, check_tech_stack, scan_secrets_and_env

SKILL_PATH = Path(__file__).resolve().parent.parent / "skills" / "predevelopment.md"

# Files the deterministic layer specifically wants content of.
WANTED_FILENAMES = (
    "README.md", "requirements.txt", "pyproject.toml", "package.json",
    "tsconfig.json", "tailwind.config.js", "docker-compose.yml", "Dockerfile",
    ".env.example", ".gitignore", "alembic.ini",
)


def _load_skill() -> str:
    return SKILL_PATH.read_text(encoding="utf-8")


def _gather(owner: str, repo: str, branch: str, token: str | None) -> tuple[list[str], dict[str, str]]:
    paths = github_service.list_tree(owner, repo, branch, token)
    # grab manifest-ish files by exact path
    wanted = [p for p in paths if p.split("/")[-1] in WANTED_FILENAMES]
    files = github_service.fetch_many(owner, repo, wanted, branch, token)
    return paths, files


def _deterministic_report(owner: str, repo: str, branch: str, paths: list[str], files: dict[str, str]) -> tuple[str, str]:
    structure = check_structure(paths)
    stack = check_tech_stack(files)
    sec = scan_secrets_and_env(files, paths)

    overall = (structure.similarity_pct + stack.aligned_pct) / 2.0
    verdict = "ALIGNED" if overall >= 70 else "NEEDS REALIGNMENT"

    header = [
        f"**Score:** {overall/10:.1f}/10",
        f"## Pre-Development Report — `{owner}/{repo}@{branch}`",
        f"**Deterministic verdict:** {verdict} (`{overall:.1f}%` combined alignment)",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Folder structure similarity | `{structure.similarity_pct:.1f}%` ({structure.template_label}) |",
        f"| Tech-stack alignment | `{stack.aligned_pct:.1f}%` |",
        f"| Hardcoded secret candidates | **{len(sec.secret_hits)}** |",
        f"| Env vars undocumented | **{len(sec.env_undocumented)}** |",
        "",
    ]
    body = "\n".join(header) + "\n" + "\n\n".join([
        structure.to_markdown(),
        stack.to_markdown(),
        sec.to_markdown(),
    ])
    summary = (
        f"{verdict}: structure {structure.similarity_pct:.0f}% vs {structure.template_label}, "
        f"stack {stack.aligned_pct:.0f}%, secrets: {len(sec.secret_hits)}."
    )
    return body, summary


def _llm_section(prompt: str) -> str:
    text = llm_service.complete(prompt)
    return "\n\n---\n\n## 🤖 LLM Deep Review\n\n" + text


def analyze_branch(owner: str, repo: str, branch: str, token: str | None, use_llm: bool = False) -> dict:
    paths, files = _gather(owner, repo, branch, token)
    report_md, summary = _deterministic_report(owner, repo, branch, paths, files)

    if use_llm:
        snapshot = github_service.fetch_branch_tree(owner, repo, branch, token)
        snap_str = "".join(f"\n### FILE: {f.path}\n```\n{f.content}\n```\n" for f in snapshot)
        prompt = f"""Audit repository against Pre-Development rubric. Augment the deterministic findings already computed (do NOT repeat them; focus on nuanced architectural issues).

# RUBRIC
{_load_skill()}

# TARGET
{owner}/{repo}@{branch}

# FILE INVENTORY ({len(paths)} files)
{chr(10).join('- ' + p for p in paths[:200])}

# FILE SAMPLES
{snap_str}

# TASK
Markdown sections:
1. Architectural nuance (DDD, separation of concerns).
2. API contract quality (if routes present).
3. DB schema / memory design quality.
4. Action items with file paths.
"""
        report_md += _llm_section(prompt)

    return {"report_md": report_md, "summary": summary, "score": _extract_score(report_md)}


def analyze_pr(owner: str, repo: str, pr_number: int, token: str | None, use_llm: bool = False) -> dict:
    pr = github_service.fetch_pr_diff(owner, repo, pr_number, token)

    # Deterministic: lint the diff itself for secrets + env usage
    diff_files = {f["filename"]: f["patch"] or "" for f in pr["files"]}
    sec = scan_secrets_and_env(diff_files, list(diff_files.keys()))

    header = [
        f"**Score:** {'7.0' if not sec.secret_hits else '4.0'}/10",
        f"## Pre-Development PR Review — `{owner}/{repo}` PR #{pr['number']}",
        f"**Title:** {pr['title']}",
        f"**Flow:** `{pr['head']}` → `{pr['base']}`",
        "",
        f"- Files changed: **{len(pr['files'])}**",
        f"- Secret candidates in diff: **{len(sec.secret_hits)}**",
        f"- Env vars referenced in diff: **{len(sec.env_vars_used)}**",
        "",
    ]
    body = "\n".join(header) + "\n" + sec.to_markdown()
    summary = f"PR #{pr['number']}: {pr['title']} — secrets {len(sec.secret_hits)}."

    if use_llm:
        diff_block = "\n\n".join(
            f"### {f['filename']} ({f['status']}, +{f['additions']}/-{f['deletions']})\n```diff\n{f['patch']}\n```"
            for f in pr["files"]
        )
        prompt = f"""Pre-Development review of PR against rubric. Focus on NEW code.

# RUBRIC
{_load_skill()}

# PR
{owner}/{repo} PR#{pr['number']} — {pr['title']}
{pr['base']} <- {pr['head']}

{pr['body']}

# DIFFS
{diff_block}

# TASK
- Rubric compliance of new code.
- Risks introduced.
- Required pre-merge changes with file+line.
"""
        body += _llm_section(prompt)

    return {"report_md": body, "summary": summary, "score": _extract_score(body)}


def _extract_score(md: str) -> str:
    m = re.search(r"Score:\**\s*(\d+(?:\.\d+)?\s*/\s*10)", md)
    return m.group(1) if m else ""
