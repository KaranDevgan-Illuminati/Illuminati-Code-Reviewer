import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String, Text

from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String, nullable=False)
    description = Column(Text, default="")
    repo_url = Column(String, nullable=False)  # e.g. https://github.com/owner/repo
    repo_owner = Column(String, nullable=False)
    repo_name = Column(String, nullable=False)
    default_branch = Column(String, default="main")
    github_token = Column(String, default="")  # optional per-project token
    created_at = Column(DateTime, default=datetime.utcnow)
