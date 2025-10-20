from PIL import Image
import io
from fastapi import HTTPException, UploadFile
from app.utils.validators import validate_file, validate_file_size
from app.models.responses import FileInfoResponse

class ImageService:
    """Service for image processing operations"""
    
    @staticmethod
    async def process_upload(file: UploadFile) -> FileInfoResponse:
        """
        Process uploaded image file.
        
        Args:
            file: Uploaded file
            
        Returns:
            FileInfoResponse with image details
            
        Raises:
            HTTPException: If validation fails or image is invalid
        """
        # Validate file extension
        validate_file(file)
        
        # Read file content
        contents = await file.read()
        file_size = len(contents)
        
        # Validate file size
        validate_file_size(file_size)
        
        # Try to open and validate image
        try:
            image = Image.open(io.BytesIO(contents))
            width, height = image.size
            format_type = image.format
            mode = image.mode
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail="Invalid image file or corrupted data"
            )
        
        # Return file info
        return FileInfoResponse(
            filename=file.filename,
            content_type=file.content_type,
            size_bytes=file_size,
            size_mb=round(file_size / 1024 / 1024, 2),
            dimensions={"width": width, "height": height},
            format=format_type,
            mode=mode
        )