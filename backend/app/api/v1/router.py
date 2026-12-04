from fastapi import APIRouter

from app.api.v1.endpoints import predeployment, predevelopment, projects

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(projects.router)
api_router.include_router(predevelopment.router)
api_router.include_router(predeployment.router)
