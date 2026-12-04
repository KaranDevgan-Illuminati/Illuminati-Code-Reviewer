"""Folder-structure compliance check vs PREDEVELOPMENT-SKILL templates.

Fully deterministic — no LLM required. Computes % similarity against each
template, picks best fit, reports missing + extra paths.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

# Expected directories / files, extracted from PREDEVELOPMENT-SKILL.md sections 3A-3D.
# We treat any entry ending with "/" as a directory prefix (match if ANY path starts with it).
# Others are exact-file or filename-suffix matches.

TEMPLATES: dict[str, dict] = {
    "python_ai_agent": {
        "label": "Python AI Agent Project (Skill §3A)",
        "indicators": ["src/agent/", "src/tools/", "src/prompts/"],
        "required": [
            "README.md", "requirements.txt", ".gitignore", "main.py",
            "src/agent/", "src/agent/agent.py", "src/agent/executor.py",
            "src/agent/state.py", "src/agent/memory.py",
            "src/tools/", "src/models/", "src/prompts/",
            "src/utils/", "src/utils/logger.py", "src/utils/config.py",
            "src/api/", "src/api/routes.py", "src/api/schemas.py",
            "tests/", "data/", "logs/",
        ],
    },
    "ts_mcp_agent": {
        "label": "Advanced TS/Node MCP Agent (Skill §3B)",
        "indicators": ["src/agents/", "src/mcp/", "src/workflows/"],
        "required": [
            "src/agents/", "src/tools/", "src/memory/", "src/workflows/",
            "src/mcp/", "src/prompts/", "src/middleware/", "src/types/",
            "config/", "tests/", "package.json",
        ],
    },
    "fastapi_backend": {
        "label": "Standard FastAPI Backend (Skill §3C)",
        "indicators": ["app/api/v1/", "app/core/", "app/schemas/"],
        "required": [
            "app/", "app/api/", "app/api/v1/", "app/api/v1/endpoints/",
            "app/api/v1/router.py", "app/core/", "app/models/",
            "app/schemas/", "app/services/", "app/repositories/",
            "app/main.py", "alembic/", "tests/", "Dockerfile",
            "requirements.txt", ".env.example",
        ],
    },
    "react_frontend": {
        "label": "Standard React/Next Frontend (Skill §3D)",
        "indicators": ["src/app/", "src/components/", "tailwind.config.js"],
        "required": [
            "public/", "src/", "src/app/", "src/components/",
            "src/components/ui/", "src/components/shared/",
            "src/hooks/", "src/lib/", "src/store/", "src/types/",
            "tailwind.config.js", "tsconfig.json", "package.json", ".env.example",
        ],
    },
}


@dataclass
class StructureReport:
    template_key: str
    template_label: str
    similarity_pct: float
    matched: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    all_scores: dict[str, float] = field(default_factory=dict)
    aligned: bool = False  # True if similarity >= threshold

    def to_markdown(self, threshold: float = 70.0) -> str:
        verdict = "✅ Aligned" if self.similarity_pct >= threshold else "⚠️ Not aligned"
        lines = [
            "### 📂 Folder Structure Compliance",
            f"**Detected template:** {self.template_label}",
            f"**Similarity:** `{self.similarity_pct:.1f}%` — {verdict} "
            f"(threshold: {threshold:.0f}%)",
            "",
            "**All template match scores:**",
        ]
        for k, pct in sorted(self.all_scores.items(), key=lambda x: -x[1]):
            lines.append(f"- {TEMPLATES[k]['label']}: `{pct:.1f}%`")
        lines.append("")
        if self.missing:
            lines.append(f"**Missing / Expected paths ({len(self.missing)}):**")
            for p in self.missing:
                lines.append(f"- ❌ `{p}`")
            lines.append("")
        if self.similarity_pct < threshold:
            lines.append(
                "> ⚠️  Your codebase is **not aligned** with the pre-decided folder "
                "structure from `PREDEVELOPMENT-SKILL.md`. Consider realigning the paths "
                "above to match the chosen template."
            )
        return "\n".join(lines)


def _path_matches(expected: str, paths: Iterable[str]) -> bool:
    """`expected` may be a dir prefix ('src/tools/'), exact path, or basename match."""
    if expected.endswith("/"):
        return any(p.startswith(expected) or p == expected.rstrip("/") for p in paths)
    # exact path or any file whose basename matches
    return any(p == expected or p.split("/")[-1] == expected for p in paths)


def _score_template(required: list[str], paths: list[str]) -> tuple[float, list[str], list[str]]:
    matched, missing = [], []
    for e in required:
        if _path_matches(e, paths):
            matched.append(e)
        else:
            missing.append(e)
    pct = (len(matched) / len(required) * 100.0) if required else 0.0
    return pct, matched, missing


def _detect_template(paths: list[str]) -> str:
    """Pick template whose indicators best match; fallback to best overall score."""
    best_key = None
    best_hits = -1
    for key, tpl in TEMPLATES.items():
        hits = sum(1 for ind in tpl["indicators"] if _path_matches(ind, paths))
        if hits > best_hits:
            best_hits = hits
            best_key = key
    return best_key or "fastapi_backend"


def check_structure(paths: list[str], force_template: str | None = None) -> StructureReport:
    all_scores: dict[str, float] = {}
    for key, tpl in TEMPLATES.items():
        pct, _, _ = _score_template(tpl["required"], paths)
        all_scores[key] = pct

    chosen = force_template if force_template in TEMPLATES else _detect_template(paths)
    tpl = TEMPLATES[chosen]
    pct, matched, missing = _score_template(tpl["required"], paths)
    return StructureReport(
        template_key=chosen,
        template_label=tpl["label"],
        similarity_pct=pct,
        matched=matched,
        missing=missing,
        all_scores=all_scores,
        aligned=pct >= 70.0,
    )
