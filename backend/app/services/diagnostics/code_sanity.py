"""Deterministic code-sanity + deployment-readiness checks.

Covers (from PREDEPLOYMENT-SKILL): lint config, tests, dead-code smells,
Dockerfile, CI/CD, /health endpoint, structured logging, docs.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class SanityCheck:
    name: str
    passed: bool
    detail: str = ""

    def md(self) -> str:
        mark = "✅" if self.passed else "❌"
        return f"- {mark} **{self.name}** — {self.detail}"


@dataclass
class SanityReport:
    checks: list[SanityCheck] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)

    @property
    def passed(self) -> int:
        return sum(1 for c in self.checks if c.passed)

    @property
    def total(self) -> int:
        return len(self.checks)

    @property
    def score_pct(self) -> float:
        return (self.passed / self.total * 100.0) if self.total else 0.0

    def to_markdown(self) -> str:
        lines = [
            "### 🧹 Code Sanity & Deployment Readiness (deterministic)",
            f"**Passed:** `{self.passed}/{self.total}` ({self.score_pct:.1f}%)",
            "",
        ]
        lines += [c.md() for c in self.checks]
        lines.append("")
        if self.stats:
            lines.append("**Code smell counts (whole repo):**")
            for k, v in self.stats.items():
                lines.append(f"- `{k}`: **{v}**")
        return "\n".join(lines)


def _any_path(paths: list[str], *needles: str) -> bool:
    return any(any(n in p for n in needles) for p in paths)


def _grep_count(files: dict[str, str], pattern: str, ext: tuple = (".py", ".ts", ".tsx", ".js", ".jsx")) -> int:
    rx = re.compile(pattern)
    n = 0
    for path, content in files.items():
        if not path.endswith(ext):
            continue
        n += len(rx.findall(content))
    return n


def run_code_sanity(files: dict[str, str], all_paths: list[str]) -> SanityReport:
    rep = SanityReport()

    # --- presence checks ---
    rep.checks.append(SanityCheck(
        "README present",
        any(p.lower() == "readme.md" for p in all_paths),
        "A top-level `README.md` is required.",
    ))
    rep.checks.append(SanityCheck(
        "License file",
        _any_path(all_paths, "LICENSE", "LICENSE.md", "license"),
        "Add a LICENSE file.",
    ))
    rep.checks.append(SanityCheck(
        "Tests directory",
        _any_path(all_paths, "tests/", "test/", "__tests__/", "spec/"),
        "No `tests/` directory found.",
    ))
    rep.checks.append(SanityCheck(
        "Dockerfile",
        any(p == "Dockerfile" or p.endswith("/Dockerfile") for p in all_paths),
        "Needed for containerized deploy (Skill §7).",
    ))
    rep.checks.append(SanityCheck(
        "docker-compose",
        _any_path(all_paths, "docker-compose.yml", "docker-compose.yaml", "compose.yml"),
        "Recommended for local DB/Redis/Vector services.",
    ))
    rep.checks.append(SanityCheck(
        "CI/CD workflow",
        _any_path(all_paths, ".github/workflows/", ".gitlab-ci.yml", ".circleci/"),
        "No GitHub Actions / GitLab CI / CircleCI configuration detected.",
    ))
    rep.checks.append(SanityCheck(
        "Lint config (Ruff/Black/ESLint/Prettier)",
        _any_path(all_paths, "ruff.toml", ".ruff.toml", ".eslintrc", "eslint.config", ".prettierrc", "pyproject.toml"),
        "Enforce linting per Skill §1.",
    ))
    rep.checks.append(SanityCheck(
        ".env.example provided",
        any(p.endswith(".env.example") for p in all_paths),
        "Document required env vars.",
    ))
    rep.checks.append(SanityCheck(
        "Dependency manifest",
        _any_path(all_paths, "requirements.txt", "pyproject.toml", "package.json", "Pipfile", "go.mod"),
        "Package manifest missing.",
    ))

    # --- content-based checks ---
    all_text = "\n".join(files.values())

    has_health = bool(re.search(r"(/health|/status|/healthz)", all_text))
    rep.checks.append(SanityCheck(
        "Health check endpoint",
        has_health,
        "No `/health` or `/status` route string found (Skill §8).",
    ))

    structured_log = bool(re.search(r"(structlog|logging\.getLogger|winston|pino|logger\s*=)", all_text))
    rep.checks.append(SanityCheck(
        "Logging configured",
        structured_log,
        "No logger setup detected (Skill §8).",
    ))

    rate_limit = bool(re.search(r"(slowapi|limiter|RateLimit|express-rate-limit|rate-limit)", all_text, re.I))
    rep.checks.append(SanityCheck(
        "Rate limiting",
        rate_limit,
        "No rate-limit middleware detected (Skill §3 of pre-deploy).",
    ))

    cors_set = bool(re.search(r"CORSMiddleware|cors\(", all_text))
    rep.checks.append(SanityCheck(
        "CORS configured",
        cors_set,
        "Set explicit allowed origins before deploy.",
    ))

    uses_pydantic_settings = "pydantic_settings" in all_text or "BaseSettings" in all_text
    rep.checks.append(SanityCheck(
        "Typed config loader",
        uses_pydantic_settings or "zod" in all_text.lower(),
        "Use `pydantic-settings` / `zod` to validate env at startup (Skill §9).",
    ))

    has_api_versioning = bool(re.search(r"/api/v\d+", all_text))
    rep.checks.append(SanityCheck(
        "API versioning (`/api/vN`)",
        has_api_versioning,
        "Prefix routes with `/api/v1/...` (Skill §7).",
    ))

    # --- code smell counts ---
    rep.stats["TODO/FIXME"] = _grep_count(files, r"\b(TODO|FIXME|XXX|HACK)\b")
    rep.stats["print() calls (py)"] = _grep_count(files, r"(^|\s)print\s*\(", ext=(".py",))
    rep.stats["console.log (js/ts)"] = _grep_count(files, r"console\.log\s*\(", ext=(".ts", ".tsx", ".js", ".jsx"))
    rep.stats["bare except (py)"] = _grep_count(files, r"except\s*:", ext=(".py",))
    rep.stats["eval() usage"] = _grep_count(files, r"\beval\s*\(")
    rep.stats["http:// hardcoded (non-localhost)"] = _grep_count(
        files, r"http://(?!localhost|127\.0\.0\.1|0\.0\.0\.0)[^\s'\"]+",
    )
    rep.stats["localhost hardcoded"] = _grep_count(files, r"localhost|127\.0\.0\.1")

    return rep
