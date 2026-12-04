"""Pre-Development feature endpoints. KEPT SEPARATE from pre-deployment."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.analysis import Analysis
from app.models.project import Project
from app.schemas.analysis import AnalysisOut, AnalysisRequest
from app.services import predevelopment_service

router = APIRouter(prefix="/predevelopment", tags=["predevelopment"])
FEATURE = "predevelopment"


@router.post("/projects/{project_id}/analyze", response_model=AnalysisOut)
def run_analysis(project_id: str, payload: AnalysisRequest, db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(404, "Project not found")

    record = Analysis(
        project_id=project_id, feature=FEATURE,
        target_type=payload.target_type, target_ref=payload.target_ref,
        status="running",
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    try:
        if payload.target_type == "branch":
            result = predevelopment_service.analyze_branch(
                p.repo_owner, p.repo_name, payload.target_ref, p.github_token or None,
                use_llm=payload.use_llm,
            )
        else:
            try:
                pr_number = int(payload.target_ref)
            except ValueError:
                raise HTTPException(400, "PR target_ref must be a PR number")
            result = predevelopment_service.analyze_pr(
                p.repo_owner, p.repo_name, pr_number, p.github_token or None,
                use_llm=payload.use_llm,
            )
        record.report_md = result["report_md"]
        record.summary = result["summary"]
        record.score = result["score"]
        record.status = "done"
    except HTTPException:
        record.status = "failed"
        db.commit()
        raise
    except Exception as e:
        record.status = "failed"
        record.summary = f"Error: {e}"
        db.commit()
        raise HTTPException(500, f"Analysis failed: {e}")
    finally:
        record.finished_at = datetime.utcnow()
        db.commit()
        db.refresh(record)
    return record


@router.get("/projects/{project_id}/analyses", response_model=list[AnalysisOut])
def list_analyses(project_id: str, db: Session = Depends(get_db)):
    return (
        db.query(Analysis)
        .filter(Analysis.project_id == project_id, Analysis.feature == FEATURE)
        .order_by(Analysis.created_at.desc())
        .all()
    )


@router.get("/analyses/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: str, db: Session = Depends(get_db)):
    a = db.get(Analysis, analysis_id)
    if not a or a.feature != FEATURE:
        raise HTTPException(404, "Analysis not found")
    return a


@router.delete("/analyses/{analysis_id}", status_code=204)
def delete_analysis(analysis_id: str, db: Session = Depends(get_db)):
    a = db.get(Analysis, analysis_id)
    if not a or a.feature != FEATURE:
        raise HTTPException(404, "Analysis not found")
    db.delete(a)
    db.commit()
