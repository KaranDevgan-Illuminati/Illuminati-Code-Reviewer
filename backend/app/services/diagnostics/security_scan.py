"""Security grep scan — hardcoded secrets, env usage, .gitignore hygiene.

Fully deterministic. Patterns inspired by common SAST rules.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# High-confidence secret patterns
SECRET_PATTERNS: list[tuple[str, str]] = [
    ("AWS Access Key", r"AKIA[0-9A-Z]{16}"),
    ("AWS Secret",     r"(?i)aws_secret_access_key\s*=\s*['\"][A-Za-z0-9/+=]{40}['\"]"),
    ("GitHub Token",   r"gh[pousr]_[A-Za-z0-9]{36,}"),
    ("OpenAI Key",     r"sk-[A-Za-z0-9]{20,}"),
    ("Anthropic Key",  r"sk-ant-[A-Za-z0-9\-_]{20,}"),
    ("Google API Key", r"AIza[0-9A-Za-z\-_]{35}"),
    ("Slack Token",    r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("JWT",            r"eyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+"),
    ("Private Key",    r"-----BEGIN (RSA|EC|OPENSSH|DSA|PGP) PRIVATE KEY-----"),
    ("Generic Password=", r"(?i)(password|passwd|pwd)\s*=\s*['\"][^'\"\s]{6,}['\"]"),
    ("Generic Secret=",   r"(?i)(secret|api[_-]?key|token)\s*=\s*['\"][A-Za-z0-9_\-]{16,}['\"]"),
    ("Hardcoded Postgres URL", r"postgres(?:ql)?://[^:\s]+:[^@\s]+@[^\s'\"]+"),
    ("Hardcoded MongoDB URL",  r"mongodb(?:\+srv)?://[^:\s]+:[^@\s]+@[^\s'\"]+"),
]

ENV_REF_RE = re.compile(r"os\.environ(?:\.get)?\(\s*['\"]([A-Z_][A-Z0-9_]*)['\"]|os\.getenv\(\s*['\"]([A-Z_][A-Z0-9_]*)['\"]|process\.env\.([A-Z_][A-Z0-9_]*)")

# Files we never scan for secrets (noise)
SKIP_PATH_PREFIXES = ("node_modules/", ".git/", "dist/", "build/", "__pycache__/", ".venv/", "venv/")
SKIP_SUFFIXES = (".lock", ".min.js", ".map", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".ico", ".svg")


@dataclass
class SecretHit:
    kind: str
    path: str
    line: int
    excerpt: str


@dataclass
class SecurityReport:
    secret_hits: list[SecretHit] = field(default_factory=list)
    env_vars_used: set[str] = field(default_factory=set)
    env_vars_documented: set[str] = field(default_factory=set)
    env_undocumented: set[str] = field(default_factory=set)
    gitignore_has_env: bool = False
    env_committed: bool = False

    def to_markdown(self) -> str:
        lines = ["### 🔐 Security & Secret Scan (deterministic)"]
        lines.append(f"- Hardcoded secret candidates: **{len(self.secret_hits)}**")
        lines.append(f"- Env vars referenced in code: **{len(self.env_vars_used)}**")
        lines.append(f"- Env vars documented in `.env.example`: **{len(self.env_vars_documented)}**")
        lines.append(f"- `.gitignore` excludes `.env`: {'✅' if self.gitignore_has_env else '❌'}")
        lines.append(f"- Raw `.env` committed to repo: {'❌ YES — REMOVE' if self.env_committed else '✅ no'}")
        lines.append("")

        if self.secret_hits:
            lines.append("**🚨 Potential hardcoded secrets:**")
            lines.append("")
            lines.append("| Kind | File | Line | Excerpt |")
            lines.append("|---|---|---|---|")
            for h in self.secret_hits[:50]:
                exc = h.excerpt.replace("|", "\\|")[:80]
                lines.append(f"| {h.kind} | `{h.path}` | {h.line} | `{exc}` |")
            if len(self.secret_hits) > 50:
                lines.append(f"\n_… {len(self.secret_hits) - 50} more omitted._")
            lines.append("")
        else:
            lines.append("✅ No hardcoded secrets detected by pattern scan.\n")

        if self.env_undocumented:
            lines.append("**⚠️  Env vars used in code but missing from `.env.example`:**")
            for v in sorted(self.env_undocumented):
                lines.append(f"- `{v}`")
            lines.append("")
        return "\n".join(lines)


def _skip(path: str) -> bool:
    if any(path.startswith(p) for p in SKIP_PATH_PREFIXES):
        return True
    if path.endswith(SKIP_SUFFIXES):
        return True
    return False


def _parse_env_example(content: str) -> set[str]:
    out = set()
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key = line.split("=", 1)[0].strip()
            if re.fullmatch(r"[A-Z_][A-Z0-9_]*", key):
                out.add(key)
    return out


def scan_secrets_and_env(files: dict[str, str], all_paths: list[str]) -> SecurityReport:
    rep = SecurityReport()

    # .gitignore + .env presence
    gi = files.get(".gitignore", "")
    rep.gitignore_has_env = bool(re.search(r"(^|\n)\s*\.env(\s|$)", gi))
    rep.env_committed = any(p == ".env" or p.endswith("/.env") for p in all_paths)

    # Documented env vars
    for key in (".env.example", ".env.sample", "env.example"):
        if key in files:
            rep.env_vars_documented |= _parse_env_example(files[key])

    # Scan all provided files
    compiled = [(name, re.compile(pat)) for name, pat in SECRET_PATTERNS]
    for path, content in files.items():
        if _skip(path):
            continue
        # env var usage
        for m in ENV_REF_RE.finditer(content):
            var = next((g for g in m.groups() if g), None)
            if var:
                rep.env_vars_used.add(var)
        # secret patterns, line-by-line for context
        for lineno, line in enumerate(content.splitlines(), start=1):
            for name, rx in compiled:
                if rx.search(line):
                    # heuristic: ignore obvious placeholders
                    low = line.lower()
                    if any(x in low for x in ("example", "your_", "xxxx", "placeholder", "changeme", "<redacted>")):
                        continue
                    rep.secret_hits.append(SecretHit(name, path, lineno, line.strip()[:200]))

    rep.env_undocumented = rep.env_vars_used - rep.env_vars_documented
    return rep
