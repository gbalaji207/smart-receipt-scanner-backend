import base64
import json
import time
from io import BytesIO
from typing import Optional
from openai import OpenAI
from PIL import Image
from fastapi import HTTPException
from app.config import get_settings
from app.models.receipt import ReceiptData, ReceiptItem

settings = get_settings()

class VisionService:
    """Service for GPT-4 Vision API operations"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
    
    def _encode_image(self, image_bytes: bytes) -> str:
        """Convert image bytes to base64 string"""
        return base64.b64encode(image_bytes).decode('utf-8')
    
    def _optimize_image(self, image_bytes: bytes) -> bytes:
        """
        Optimize image for Vision API:
        - Resize if too large (max 2000px on longest side)
        - Convert to RGB if needed
        - Compress to reduce tokens/cost
        """
        try:
            image = Image.open(BytesIO(image_bytes))
            
            # Convert to RGB if necessary (removes alpha channel)
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            # Resize if too large
            max_dimension = 2000
            if max(image.size) > max_dimension:
                ratio = max_dimension / max(image.size)
                new_size = tuple(int(dim * ratio) for dim in image.size)
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            # Save optimized image to bytes
            output = BytesIO()
            image.save(output, format='JPEG', quality=85, optimize=True)
            return output.getvalue()
            
        except Exception as e:
            # If optimization fails, return original
            return image_bytes
    
    def _create_extraction_prompt(self) -> str:
        """Create the prompt for receipt extraction"""
        return """Analyze this receipt image and extract structured data.

Extract the following information:
- merchant_name: Store or restaurant name
- date: Transaction date (YYYY-MM-DD format)
- time: Transaction time (HH:MM format)
- total: Total amount paid
- subtotal: Subtotal before tax
- tax: Tax amount
- items: List of purchased items with name, quantity, unit_price, total_price
- payment_method: How payment was made (cash, card, etc.)
- category: Receipt type (food, retail, gas, groceries, restaurant, etc.)
- currency: Currency code (default USD)
- confidence: Your confidence level (high/medium/low)

Return ONLY valid JSON in this exact format:
{
  "merchant_name": "string",
  "date": "YYYY-MM-DD",
  "time": "HH:MM",
  "total": 0.00,
  "subtotal": 0.00,
  "tax": 0.00,
  "items": [
    {
      "name": "string",
      "quantity": 1,
      "unit_price": 0.00,
      "total_price": 0.00
    }
  ],
  "payment_method": "string",
  "category": "string",
  "currency": "USD",
  "confidence": "high"
}

If any field is not visible or unclear, use null. Be accurate and precise."""
    
    async def extract_receipt_data(self, image_bytes: bytes) -> tuple[ReceiptData, int, int]:
        """
        Extract structured data from receipt image using GPT-4 Vision.
        
        Returns:
            tuple: (ReceiptData, tokens_used, processing_time_ms)
        """
        start_time = time.time()
        
        try:
            # Optimize image
            optimized_bytes = self._optimize_image(image_bytes)
            base64_image = self._encode_image(optimized_bytes)
            
            # Create the API request
            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": self._create_extraction_prompt()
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
                max_tokens=1000,
                temperature=0.1  # Low temperature for consistent extraction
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
            
            receipt_dict = json.loads(content)
            
            # Convert to Pydantic model
            receipt_data = ReceiptData(**receipt_dict)
            
            processing_time = int((time.time() - start_time) * 1000)
            
            return receipt_data, tokens_used, processing_time
            
        except json.JSONDecodeError as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to parse receipt data: {str(e)}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Vision API error: {str(e)}"
            )