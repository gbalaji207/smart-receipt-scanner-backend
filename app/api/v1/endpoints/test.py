from fastapi import APIRouter, HTTPException
from openai import OpenAI
from app.config import get_settings

router = APIRouter()
settings = get_settings()

@router.get("/openai-test")
async def test_openai():
    """
    Test OpenAI API connection with a simple completion.
    """
    try:
        client = OpenAI(api_key=settings.openai_api_key)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Use cheap model for testing
            messages=[
                {"role": "user", "content": "Say 'OpenAI connection successful!' in exactly 5 words."}
            ],
            max_tokens=20,
            temperature=0.3
        )
        
        return {
            "status": "success",
            "message": response.choices[0].message.content,
            "model": response.model,
            "tokens_used": response.usage.total_tokens
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"OpenAI API error: {str(e)}"
        )