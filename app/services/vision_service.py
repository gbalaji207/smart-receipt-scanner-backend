import base64
import json
import time
from openai import OpenAI
from fastapi import HTTPException
from app.config import get_settings
from app.models.receipt import ReceiptData
from app.services.image_service import ImageService
from app.models.errors import ImageValidationError, ErrorType
from app.prompts.receipt_extraction import RECEIPT_EXTRACTION_PROMPT
from app.utils.openai_error_handler import handle_openai_errors

settings = get_settings()

class VisionService:
    """Service for GPT-4 Vision API operations"""

    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.image_service = ImageService()
    
    def _encode_image(self, image_bytes: bytes) -> str:
        """Convert image bytes to base64 string"""
        return base64.b64encode(image_bytes).decode('utf-8')
    
    def _validate_receipt_data(self, receipt_data: ReceiptData) -> list[str]:
        """
        Validate receipt math and return warnings.
        
        Raises ImageValidationError if validation fails.
        """
        warnings = []

        # Check confidence level
        if receipt_data.confidence == "low":
            raise ImageValidationError(
                error_type=ErrorType.UNCLEAR_RECEIPT,
                message="Receipt image is unclear or not a valid receipt"
            )
        
        # Validate at least some key data extracted
        if not any([
            receipt_data.merchant_name,
            receipt_data.total,
            receipt_data.items
        ]):
            raise ImageValidationError(
                error_type=ErrorType.UNCLEAR_RECEIPT,
                message="Unable to extract meaningful data from image"
            )
        
        # Validate total vs subtotal + tax (if all present)
        if receipt_data.total and receipt_data.subtotal and receipt_data.tax:
            expected_total = receipt_data.subtotal + receipt_data.tax
            # Allow 0.99 variance for rounding
            if abs(receipt_data.total - expected_total) > 0.99:
                warnings.append(
                f"Math mismatch: total ({receipt_data.total}) != "
                f"subtotal ({receipt_data.subtotal}) + tax ({receipt_data.tax}) "
                f"= {expected_total:.2f} (diff: {difference:.2f})"
                )
        
        # Validate: items sum ≈ subtotal
        if receipt_data.items and receipt_data.subtotal is not None:
            items_sum = sum(
                item.total_price 
                for item in receipt_data.items 
                if item.total_price is not None
            )
            
            if items_sum > 0:
                difference = abs(receipt_data.subtotal - items_sum)
                if difference > 0.99:
                    warnings.append(
                        f"Items mismatch: items sum ({items_sum:.2f}) != "
                        f"subtotal ({receipt_data.subtotal})"
                    )

    @handle_openai_errors    
    async def extract_receipt_data(self, image_bytes: bytes) -> tuple[ReceiptData, int, int]:
        """
        Extract structured data from receipt image using GPT-4 Vision.
        
        Returns:
            tuple: (ReceiptData, tokens_used, processing_time_ms, optimization_info)
        """
        start_time = time.time()
        
        # Optimize image
        optimized_bytes, optimization_info = self.image_service.optimize_image(
            image_bytes=image_bytes,
            max_dimension=settings.vision_max_dimension,
            quality=settings.vision_jpeg_quality,
            output_format=settings.vision_output_format
        )
        base64_image = self._encode_image(optimized_bytes)
        
        # Create the API request
        response = self.client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": RECEIPT_EXTRACTION_PROMPT
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}",
                                "detail": "high"  # high/low/auto
                            }
                        }
                    ]
                }
            ],
            max_tokens=settings.openai_max_tokens,
            temperature=settings.openai_temperature
        )
        
        # Extract response
        content = response.choices[0].message.content
        tokens_used = response.usage.total_tokens
        
        # Parse JSON response
        # Remove markdown code blocks if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        try:
            receipt_dict = json.loads(content)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500,
                detail="Failed to process receipt data. Please try again."
            )
        
        receipt_data = ReceiptData(**receipt_dict)

        # BACKEND VALIDATION
        backend_warnings = self._validate_receipt_data(receipt_data)
        receipt_data.warnings = backend_warnings
        
        # UPDATE CONFIDENCE based on backend validation
        if not backend_warnings and receipt_data.confidence == "medium":
            # Model flagged as medium, but math is correct
            # Check if all required fields are present
            if (receipt_data.merchant_name and 
                receipt_data.date and 
                receipt_data.total):
                receipt_data.confidence = "high"
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return receipt_data, tokens_used, processing_time, optimization_info