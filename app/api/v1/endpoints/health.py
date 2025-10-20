from fastapi import APIRouter
from app.models.responses import HealthResponse, RootResponse
from app.config import get_settings

router = APIRouter()
settings = get_settings()

@router.get("/", response_model=RootResponse)
def read_root():
    """Root endpoint - API information"""
    return RootResponse(
        message="Receipt Scanner API is running!",
        version=settings.app_version,
        status="healthy"
    )

@router.get("/health", response_model=HealthResponse)
def health_check():
    """Health check endpoint"""
    return HealthResponse(status="ok")