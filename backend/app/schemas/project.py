from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    repo_url: str = Field(..., description="https://github.com/owner/repo")
    default_branch: Optional[str] = "main"
    github_token: Optional[str] = ""


class ProjectOut(BaseModel):
    id: str
    name: str
    description: str
    repo_url: str
    repo_owner: str
    repo_name: str
    default_branch: str
    created_at: datetime

    class Config:
        from_attributes = True


class BranchOut(BaseModel):
    name: str
    sha: str


class PullRequestOut(BaseModel):
    number: int
    title: str
    author: str
    head: str
    base: str
    state: str
    url: str
