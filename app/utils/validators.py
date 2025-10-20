from fastapi import UploadFile, HTTPException
from app.config import get_settings

settings = get_settings()

def validate_file_extension(filename: str) -> None:
    """
    Validate file extension.
    Raises HTTPException if invalid.
    """
    if not filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    file_ext = filename.split(".")[-1].lower()
    if file_ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(settings.allowed_extensions)}"
        )

def validate_file_size(file_size: int) -> None:
    """
    Validate file size.
    Raises HTTPException if too large.
    """
    if file_size > settings.max_file_size:
        max_mb = settings.max_file_size / 1024 / 1024
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {max_mb}MB"
        )

def validate_file(file: UploadFile) -> None:
    """
    Validate uploaded file (extension check).
    Raises HTTPException if invalid.
    """
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")
    
    validate_file_extension(file.filename)