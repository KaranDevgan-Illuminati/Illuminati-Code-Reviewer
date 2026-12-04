from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.project import Project
from app.schemas.project import BranchOut, ProjectCreate, ProjectOut, PullRequestOut
from app.services import github_service
from app.services.github_service import GitHubAccessError, GitHubRateLimitError

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectOut, status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    try:
        owner, repo = github_service.parse_repo_url(payload.repo_url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # validate access
    try:
        github_service.get_repo(owner, repo, payload.github_token or None)
    except GitHubRateLimitError as e:
        raise HTTPException(status_code=429, detail=str(e))
    except GitHubAccessError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Cannot access repo: {e}")

    project = Project(
        name=payload.name,
        description=payload.description or "",
        repo_url=payload.repo_url,
        repo_owner=owner,
        repo_name=repo,
        default_branch=payload.default_branch or "main",
        github_token=payload.github_token or "",
        created_at=datetime.utcnow(),
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    return db.query(Project).order_by(Project.created_at.desc()).all()


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: str, db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(404, "Project not found")
    return p


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: str, db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(404, "Project not found")
    db.delete(p)
    db.commit()


@router.get("/{project_id}/branches", response_model=list[BranchOut])
def list_branches(project_id: str, db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(404, "Project not found")
    try:
        return github_service.list_branches(p.repo_owner, p.repo_name, p.github_token or None)
    except GitHubRateLimitError as e:
        raise HTTPException(429, str(e))
    except GitHubAccessError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"GitHub error: {e}")


@router.get("/{project_id}/pulls", response_model=list[PullRequestOut])
def list_pulls(project_id: str, state: str = "open", db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(404, "Project not found")
    try:
        return github_service.list_pull_requests(p.repo_owner, p.repo_name, p.github_token or None, state=state)
    except GitHubRateLimitError as e:
        raise HTTPException(429, str(e))
    except GitHubAccessError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"GitHub error: {e}")
