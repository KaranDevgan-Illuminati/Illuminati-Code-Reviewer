import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text

from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    # feature: predevelopment | predeployment
    feature = Column(String, nullable=False, index=True)
    # target_type: branch | pr
    target_type = Column(String, nullable=False)
    target_ref = Column(String, nullable=False)  # branch name or PR number
    status = Column(String, default="pending")  # pending | running | done | failed
    summary = Column(Text, default="")
    report_md = Column(Text, default="")
    score = Column(String, default="")  # free-form (e.g., "7/10")
    created_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
