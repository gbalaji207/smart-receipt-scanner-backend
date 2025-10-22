from fastapi import APIRouter, File, UploadFile, HTTPException
from app.services.image_service import ImageService
from app.services.vision_service import VisionService
from app.models.responses import UploadResponse
from app.models.receipt import ReceiptExtractionResponse
from app.models.errors import ImageValidationError

router = APIRouter()
image_service = ImageService()
vision_service = VisionService()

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

    except ImageValidationError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error_type": e.error_type.value,
                "message": e.message
            }
        )        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing file: {str(e)}"
        )
    
@router.post("/extract", response_model=ReceiptExtractionResponse)
async def extract_receipt(file: UploadFile = File(...)):
    """
    Extract structured data from receipt image using GPT-4 Vision.
    
    - **file**: Receipt image (JPG, PNG, WEBP)
    - Max size: 5MB
    
    Returns structured receipt data with merchant, date, total, items, etc.
    """
    try:
        # Validate file
        file_info = await image_service.process_upload(file)
        
        # Read file bytes (need to read again since process_upload consumed it)
        await file.seek(0)
        image_bytes = await file.read()
        
        # Extract receipt data using Vision API
        receipt_data, tokens_used, processing_time, optimization_info = await vision_service.extract_receipt_data(image_bytes)
        
        return ReceiptExtractionResponse(
            success=True,
            message="Receipt data extracted successfully",
            receipt_data=receipt_data,
            tokens_used=tokens_used,
            processing_time_ms=processing_time,
            optimization_info=optimization_info
        )

    except ImageValidationError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error_type": e.error_type.value,
                "message": e.message
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error extracting receipt: {str(e)}"
        )    