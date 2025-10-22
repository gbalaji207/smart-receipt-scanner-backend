"""
Centralized error handling for OpenAI API calls.
Reusable across all services that use OpenAI.
"""
from typing import Callable, TypeVar, ParamSpec
from functools import wraps
from openai import (
    RateLimitError,
    AuthenticationError,
    APIConnectionError,
    APITimeoutError,
    BadRequestError,
    InternalServerError,
    APIError
)
from fastapi import HTTPException

P = ParamSpec('P')
T = TypeVar('T')

def handle_openai_errors(func: Callable[P, T]) -> Callable[P, T]:
    """
    Decorator to handle OpenAI API errors with user-friendly messages.
    
    Usage:
        @handle_openai_errors
        async def my_openai_function():
            # Your OpenAI API calls here
            pass
    """
    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        try:
            return await func(*args, **kwargs)
        
        except AuthenticationError:
            raise HTTPException(
                status_code=401,
                detail="Service authentication failed. Please check your API key configuration."
            )
        
        except RateLimitError:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please wait a moment and try again."
            )
        
        except APIConnectionError:
            raise HTTPException(
                status_code=503,
                detail="Unable to connect to the service. Please check your connection and try again."
            )
        
        except APITimeoutError:
            raise HTTPException(
                status_code=504,
                detail="Request timed out. Please try again."
            )
        
        except BadRequestError:
            raise HTTPException(
                status_code=400,
                detail="Invalid request. Please check your input and try again."
            )
        
        except InternalServerError:
            raise HTTPException(
                status_code=503,
                detail="Service temporarily unavailable. Please try again in a few moments."
            )
        
        except APIError:
            raise HTTPException(
                status_code=500,
                detail="Unable to process your request at this time. Please try again later."
            )
    
    return wrapper