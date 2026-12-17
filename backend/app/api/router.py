from fastapi import APIRouter
from app.api.routes import audit, auth, presets, projects

api_router = APIRouter()
api_router.include_router(projects.router)
api_router.include_router(audit.router)
api_router.include_router(presets.router)
api_router.include_router(auth.router)
