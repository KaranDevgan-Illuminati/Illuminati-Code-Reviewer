"""Tech-stack alignment vs PREDEVELOPMENT-SKILL §5 (deterministic)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

# Required/recommended stack signals from the skill §5.
STACK_RULES = {
    "backend": {
        "python": ["python 3.11", "python_requires", "python = \"3.1"],
        "fastapi": [r"\bfastapi\b"],
        "pydantic": [r"\bpydantic\b", r"pydantic-settings"],
        "sqlalchemy": [r"\bsqlalchemy\b"],
        "alembic": [r"\balembic\b"],
        "pytest": [r"\bpytest\b"],
        "ruff_or_black": [r"\bruff\b", r"\bblack\b"],
    },
    "frontend": {
        "react_or_next": [r"\"react\"", r"\"next\""],
        "typescript": [r"\"typescript\""],
        "tailwind": [r"tailwindcss"],
        "shadcn_or_radix": [r"@radix-ui", r"shadcn"],
        "tanstack_query": [r"@tanstack/react-query"],
        "eslint_or_prettier": [r"\"eslint\"", r"\"prettier\""],
    },
    "data": {
        "postgres": [r"psycopg", r"postgresql"],
        "redis": [r"\bredis\b"],
        "vector_db": [r"pgvector", r"qdrant", r"pinecone", r"chromadb", r"weaviate"],
    },
    "agent": {
        "langgraph_or_sdk": [r"langgraph", r"anthropic", r"openai", r"claude-agent", r"\bmcp\b"],
    },
}


@dataclass
class TechStackReport:
    detected: dict[str, dict[str, bool]] = field(default_factory=dict)
    aligned_pct: float = 0.0
    missing: list[str] = field(default_factory=list)

    def to_markdown(self) -> str:
        lines = [
            "### 🧱 Tech-Stack Alignment (vs Skill §5)",
            f"**Overall alignment:** `{self.aligned_pct:.1f}%`",
            "",
        ]
        for group, items in self.detected.items():
            lines.append(f"**{group.title()}**")
            for name, present in items.items():
                mark = "✅" if present else "❌"
                lines.append(f"- {mark} `{name}`")
            lines.append("")
        if self.missing:
            lines.append("> ⚠️  Missing recommended tech: " + ", ".join(f"`{m}`" for m in self.missing))
        return "\n".join(lines)


def _any_match(patterns: list[str], blobs: list[str]) -> bool:
    for pat in patterns:
        rx = re.compile(pat, re.IGNORECASE)
        for b in blobs:
            if rx.search(b):
                return True
    return False


def check_tech_stack(files: dict[str, str]) -> TechStackReport:
    """`files` = {path: content}. We look at manifest files only."""
    # Collect manifest contents
    manifests = []
    for path, content in files.items():
        name = path.split("/")[-1]
        if name in ("requirements.txt", "pyproject.toml", "package.json", "Pipfile", "poetry.lock"):
            manifests.append(content)
        if name == "package.json":
            try:
                pkg = json.loads(content)
                manifests.append(json.dumps({
                    **pkg.get("dependencies", {}),
                    **pkg.get("devDependencies", {}),
                }))
            except Exception:
                pass
    if not manifests:
        manifests = list(files.values())

    report = TechStackReport()
    total, hits = 0, 0
    for group, items in STACK_RULES.items():
        report.detected[group] = {}
        for name, pats in items.items():
            present = _any_match(pats, manifests)
            report.detected[group][name] = present
            total += 1
            if present:
                hits += 1
            else:
                report.missing.append(f"{group}.{name}")
    report.aligned_pct = (hits / total * 100.0) if total else 0.0
    return report
