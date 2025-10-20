from fastapi import FastAPI

# Create FastAPI app instance
app = FastAPI(
    title="Receipt Scanner API",
    description="AI-powered receipt scanning with GPT-4 Vision",
    version="1.0.0"
)

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Receipt Scanner API is running!",
        "version": "1.0.0",
        "status": "healthy"
    }

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok"}