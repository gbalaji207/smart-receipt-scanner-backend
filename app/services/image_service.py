from PIL import Image
import io
from fastapi import HTTPException, UploadFile
from app.utils.validators import validate_file, validate_file_size
from app.models.responses import FileInfoResponse
from app.models.errors import ImageValidationError, ErrorType
from app.config import get_settings

settings = get_settings()

class ImageService:
    """Service for image processing operations"""
    
    MIN_DIMENSION = 100  # Minimum width or height in pixels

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
            ImageValidationError: If image dimensions are too small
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

            # Validate dimensions
            if min(width, height) < settings.min_image_dimension:
                raise ImageValidationError(
                    error_type=ErrorType.INVALID_IMAGE,
                    message=f"Image too small: {width}x{height}px. Minimum dimension: {settings.min_image_dimension}px"
                )

        except ImageValidationError:
            # Re-raise our custom error
            raise    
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
    
    @staticmethod
    def optimize_image(
        image_bytes: bytes,
        max_dimension: int = 2000,
        quality: int = 85,
        output_format: str = 'JPEG'
    ) -> tuple[bytes, dict]:
        """
        Optimize image with configurable parameters (REUSABLE).
        
        Args:
            image_bytes: Original image bytes
            max_dimension: Maximum width or height (default 2000)
            quality: JPEG quality 1-100 (default 85)
            output_format: Output format - JPEG, PNG, WEBP (default JPEG)
        
        Returns:
            tuple: (optimized_bytes, optimization_info)
        """
        try:
            original_size = len(image_bytes)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Store original dimensions
            original_width, original_height = image.size

            # Handle EXIF orientation (auto-rotate based on camera metadata)
            try:
                from PIL import ImageOps
                image = ImageOps.exif_transpose(image)
                was_rotated = True
            except Exception:
                # If EXIF orientation fails, continue without rotation
                was_rotated = False
            
            # Convert to RGB if necessary (for JPEG)
            if output_format == 'JPEG' and image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            # Resize if too large
            new_width, new_height = original_width, original_height
            if max(image.size) > max_dimension:
                ratio = max_dimension / max(image.size)
                new_width = int(original_width * ratio)
                new_height = int(original_height * ratio)
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Save optimized image to bytes
            output = io.BytesIO()
            save_kwargs = {'format': output_format, 'optimize': True}
            
            if output_format == 'JPEG':
                save_kwargs['quality'] = quality
            elif output_format == 'WEBP':
                save_kwargs['quality'] = quality
            
            image.save(output, **save_kwargs)
            optimized_bytes = output.getvalue()
            optimized_size = len(optimized_bytes)
            
            # Calculate optimization metrics
            optimization_info = {
                "original_size_kb": round(original_size / 1024, 2),
                "optimized_size_kb": round(optimized_size / 1024, 2),
                "reduction_percent": round((1 - optimized_size / original_size) * 100, 1) if original_size > 0 else 0,
                "original_dimensions": f"{original_width}x{original_height}",
                "final_dimensions": f"{new_width}x{new_height}",
                "resized": new_width != original_width,
                "rotated": was_rotated,
                "output_format": output_format
            }
            
            return optimized_bytes, optimization_info
            
        except Exception as e:
            # If optimization fails, return original (failsafe)
            return image_bytes, {
                "error": f"Optimization failed: {str(e)}",
                "using_original": True
            }    