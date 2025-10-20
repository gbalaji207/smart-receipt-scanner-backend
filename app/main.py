from fastapi import FastAPI
from app.config import get_settings
from app.api.v1.router import api_router

settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version
)

# Include API v1 router
app.include_router(api_router, prefix="/api/v1")

# Root redirect (optional - points to API docs)
@app.get("/")
def root():
    return {
        "message": "Receipt Scanner API",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/api/v1/health"
    }