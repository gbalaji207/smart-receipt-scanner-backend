from fastapi import APIRouter
from app.api.v1.endpoints import health, receipts, test

# Create v1 API router
api_router = APIRouter()

# Include health endpoints
api_router.include_router(health.router, tags=["health"])
api_router.include_router(receipts.router, prefix="/receipts", tags=["receipts"])
api_router.include_router(test.router, prefix="/test", tags=["test"])