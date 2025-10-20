from fastapi import APIRouter, File, UploadFile, HTTPException
from app.services.image_service import ImageService
from app.models.responses import UploadResponse

router = APIRouter()
image_service = ImageService()

@router.post("/upload", response_model=UploadResponse)
async def upload_receipt(file: UploadFile = File(...)):
    """
    Upload a receipt image for processing.
    
    - **file**: Image file (JPG, PNG, WEBP)
    - Max size: 5MB
    
    Returns file information including dimensions and format.
    """
    try:
        file_info = await image_service.process_upload(file)
        
        return UploadResponse(
            message="File uploaded successfully",
            file_info=file_info
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing file: {str(e)}"
        )