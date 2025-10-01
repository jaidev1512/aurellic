from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# from dotenv import load_dotenv

# Load environment variables from .env file
# load_dotenv()  # Commented out due to encoding issues
from app.routes.summarize import router as summarize_router
from app.routes.chat import router as chat_router
from app.routes.notes import router as notes_router
from app.routes.config import router as config_router
from app.routes.test import router as test_router
from app.db.notes_db import init_db

app = FastAPI(title="Aurelic - AI Note-Taking App", version="1.0.0")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# Include routers
app.include_router(summarize_router, prefix="/api", tags=["summarize"])
app.include_router(chat_router, prefix="/api", tags=["chat"])
app.include_router(notes_router, prefix="/api", tags=["notes"])
app.include_router(config_router, prefix="/api", tags=["config"])
app.include_router(test_router, prefix="/api", tags=["testing"])

@app.get("/")
async def root():
    return {"message": "Aurelic API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 