from enum import Enum

class ErrorType(str, Enum):
    """Error type classification"""
    INVALID_IMAGE = "invalid_image"
    UNCLEAR_RECEIPT = "unclear_receipt"
    API_ERROR = "api_error"

class ImageValidationError(Exception):
    """Custom exception for image validation and processing errors"""
    def __init__(self, error_type: ErrorType, message: str):
        self.error_type = error_type
        self.message = message
        super().__init__(message)