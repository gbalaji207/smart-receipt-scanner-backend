from pydantic import BaseModel

class HealthResponse(BaseModel):
    """Health check response"""
    status: str

class RootResponse(BaseModel):
    """Root endpoint response"""
    message: str
    version: str
    status: str

class FileInfoResponse(BaseModel):
    """File information response"""
    filename: str
    content_type: str
    size_bytes: int
    size_mb: float
    dimensions: dict[str, int]
    format: str
    mode: str

class UploadResponse(BaseModel):
    """Upload success response"""
    message: str
    file_info: FileInfoResponse