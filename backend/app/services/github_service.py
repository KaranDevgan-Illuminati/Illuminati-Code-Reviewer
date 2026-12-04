"""GitHub integration: list branches, PRs, fetch file tree & diffs."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional

from github import Auth, Github, GithubException
from github.Repository import Repository

from app.core.config import settings

REPO_URL_RE = re.compile(r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>[^/.]+)")


class GitHubRateLimitError(RuntimeError):
    """Raised when the GitHub API refuses due to rate limiting."""


class GitHubAccessError(RuntimeError):
    """Raised on 404/401/403 (non-rate-limit) errors with a human message."""


def _raise_friendly(e: GithubException, context: str = "") -> None:
    status = getattr(e, "status", None)
    data = getattr(e, "data", {}) or {}
    msg = data.get("message", str(e))
    if status == 403 and "rate limit" in msg.lower():
        raise GitHubRateLimitError(
            "GitHub API rate limit exceeded. Unauthenticated clients get only 60 requests/hour. "
            "Add a GitHub Personal Access Token (classic PAT with `repo` scope) "
            "either in `backend/.env` as `GITHUB_TOKEN=...` (restart backend) or "
            "per-project in the 'GitHub Token' field."
        )
        return
    if status == 404:
        raise GitHubAccessError(f"Repo not found or no access{(' — ' + context) if context else ''}. If private, provide a token with `repo` scope.")
    if status in (401, 403):
        raise GitHubAccessError(f"GitHub denied access ({status}): {msg}. Check your token scopes.")
    raise GitHubAccessError(f"GitHub error {status}: {msg}")


def parse_repo_url(repo_url: str) -> tuple[str, str]:
    m = REPO_URL_RE.search(repo_url)
    if not m:
        raise ValueError(f"Invalid GitHub URL: {repo_url}")
    return m.group("owner"), m.group("repo")


def _client(token: Optional[str] = None) -> Github:
    tok = token or settings.GITHUB_TOKEN
    # retry=None disables PyGithub's long backoff on 403/rate-limit so errors surface fast.
    if tok:
        return Github(auth=Auth.Token(tok), retry=None, per_page=100)
    return Github(retry=None, per_page=100)


def get_repo(owner: str, repo: str, token: Optional[str] = None) -> Repository:
    try:
        return _client(token).get_repo(f"{owner}/{repo}")
    except GithubException as e:
        _raise_friendly(e, context=f"{owner}/{repo}")


@dataclass
class FileSnapshot:
    path: str
    content: str


def list_branches(owner: str, repo: str, token: Optional[str] = None) -> List[dict]:
    r = get_repo(owner, repo, token)
    return [{"name": b.name, "sha": b.commit.sha} for b in r.get_branches()]


def list_pull_requests(owner: str, repo: str, token: Optional[str] = None, state: str = "open") -> List[dict]:
    r = get_repo(owner, repo, token)
    out = []
    for pr in r.get_pulls(state=state):
        out.append({
            "number": pr.number,
            "title": pr.title,
            "author": pr.user.login if pr.user else "unknown",
            "head": pr.head.ref,
            "base": pr.base.ref,
            "state": pr.state,
            "url": pr.html_url,
        })
    return out


def list_tree(owner: str, repo: str, branch: str, token: Optional[str] = None) -> List[str]:
    """Flat list of all file paths at ref (cheap — no content fetch)."""
    r = get_repo(owner, repo, token)
    tree = r.get_git_tree(branch, recursive=True).tree
    return [t.path for t in tree if t.type == "blob"]


def fetch_file(owner: str, repo: str, path: str, branch: str, token: Optional[str] = None,
               max_bytes: int = 200_000) -> Optional[str]:
    """Fetch a single file's text content (bounded)."""
    r = get_repo(owner, repo, token)
    try:
        blob = r.get_contents(path, ref=branch)
        if isinstance(blob, list):
            return None
        raw = blob.decoded_content.decode("utf-8", errors="replace")
        return raw[:max_bytes]
    except Exception:
        return None


def fetch_many(owner: str, repo: str, paths: list[str], branch: str, token: Optional[str] = None,
               max_bytes: int = 200_000) -> dict[str, str]:
    """Fetch several files by exact path; missing ones omitted."""
    out = {}
    for p in paths:
        content = fetch_file(owner, repo, p, branch, token, max_bytes)
        if content is not None:
            out[p] = content
    return out


def fetch_branch_tree(
    owner: str, repo: str, branch: str, token: Optional[str] = None,
    max_files: int = 60, max_bytes_per_file: int = 20000,
    allow_ext: tuple = (
        ".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".java", ".rb", ".rs",
        ".md", ".yml", ".yaml", ".toml", ".json", ".sql", ".env.example",
        "Dockerfile", ".cfg", ".ini",
    ),
) -> List[FileSnapshot]:
    """Bounded snapshot of files for LLM analysis."""
    r = get_repo(owner, repo, token)
    tree = r.get_git_tree(branch, recursive=True).tree
    files: List[FileSnapshot] = []
    for item in tree:
        if item.type != "blob":
            continue
        path = item.path
        if not (path.endswith(allow_ext) or path.split("/")[-1] in allow_ext):
            continue
        if len(files) >= max_files:
            break
        try:
            blob = r.get_contents(path, ref=branch)
            if isinstance(blob, list):
                continue
            raw = blob.decoded_content.decode("utf-8", errors="replace")
            if len(raw) > max_bytes_per_file:
                raw = raw[:max_bytes_per_file] + "\n... [truncated]"
            files.append(FileSnapshot(path=path, content=raw))
        except Exception:
            continue
    return files


def fetch_pr_diff(owner: str, repo: str, pr_number: int, token: Optional[str] = None) -> dict:
    r = get_repo(owner, repo, token)
    pr = r.get_pull(pr_number)
    files = []
    for f in pr.get_files():
        files.append({
            "filename": f.filename,
            "status": f.status,
            "additions": f.additions,
            "deletions": f.deletions,
            "patch": (f.patch or "")[:8000],
        })
    return {
        "number": pr.number,
        "title": pr.title,
        "body": pr.body or "",
        "head": pr.head.ref,
        "base": pr.base.ref,
        "files": files,
    }
