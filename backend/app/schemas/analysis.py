from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel


class AnalysisRequest(BaseModel):
    target_type: Literal["branch", "pr"]
    target_ref: str  # branch name OR PR number as string
    use_llm: bool = False  # optional LLM deep-review on top of deterministic checks


class AnalysisOut(BaseModel):
    id: str
    project_id: str
    feature: str
    target_type: str
    target_ref: str
    status: str
    summary: str
    report_md: str
    score: str
    created_at: datetime
    finished_at: Optional[datetime]

    class Config:
        from_attributes = True


class ApiResponse(BaseModel):
    success: bool = True
    status_code: int = 200
    message: str = "Operation successful"
    data: Optional[dict] = None
    error: Optional[str] = None
