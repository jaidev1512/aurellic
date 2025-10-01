from fastapi import APIRouter
from app.services.embedder import embedder
from app.services.summarizer import summarizer
from app.routes.chat import chat_service
import os

router = APIRouter()

@router.get("/config")
async def get_config():
    """Get current AI service configuration"""
    openai_key = os.getenv("OPENAI_API_KEY", "")
    openai_configured = bool(openai_key) and not openai_key.startswith("sk-proj-...")
    
    return {
        "services": {
            "embeddings": {
                "preferred": "Hugging Face" if embedder.prefer_huggingface else "OpenAI",
                "model": embedder.hf_model_name if embedder.prefer_huggingface else embedder.openai_model,
                "dimension": embedder.get_embedding_dimension()
            },
            "summarization": {
                "preferred": "OpenAI (GPT-4)",
                "model": "gpt-4",
                "fallback_available": True
            },
            "chat": {
                "preferred": "OpenAI" if chat_service.prefer_openai else "Hugging Face",
                "model": "gpt-3.5-turbo" if chat_service.prefer_openai else chat_service.hf_model_name
            }
        },
        "api_keys": {
            "openai_configured": openai_configured,
            "openai_key_preview": openai_key[:10] + "..." if openai_key else "Not set",
            "huggingface_configured": bool(os.getenv("HUGGINGFACE_API_TOKEN"))
        },
        "system_status": {
            "ai_summarization_working": openai_configured,
            "fallback_summarization_available": True,
            "vector_store_working": True,
            "pdf_processing_available": True
        }
    }

@router.post("/config/embeddings/openai")
async def switch_embeddings_to_openai():
    """Switch embedding service to OpenAI"""
    embedder.switch_to_openai()
    return {"message": "Switched embeddings to OpenAI", "dimension": embedder.get_embedding_dimension()}

@router.post("/config/embeddings/huggingface")
async def switch_embeddings_to_hf():
    """Switch embedding service to Hugging Face"""
    embedder.switch_to_huggingface()
    return {"message": "Switched embeddings to Hugging Face", "dimension": embedder.get_embedding_dimension()}

@router.post("/config/summarization/openai")
async def switch_summarization_to_openai():
    """Switch summarization service to OpenAI"""
    summarizer.switch_to_openai()
    return {"message": "Switched summarization to OpenAI"}

@router.post("/config/summarization/huggingface")
async def switch_summarization_to_hf():
    """Switch summarization service to Hugging Face"""
    summarizer.switch_to_huggingface()
    return {"message": "Switched summarization to Hugging Face"}

@router.post("/config/chat/openai")
async def switch_chat_to_openai():
    """Switch chat service to OpenAI"""
    chat_service.switch_to_openai()
    return {"message": "Switched chat to OpenAI"}

@router.post("/config/chat/huggingface")
async def switch_chat_to_hf():
    """Switch chat service to Hugging Face"""
    chat_service.switch_to_huggingface()
    return {"message": "Switched chat to Hugging Face"}

@router.post("/config/cost-optimized")
async def enable_cost_optimized_mode():
    """Enable cost-optimized mode (prefer Hugging Face)"""
    embedder.switch_to_huggingface()
    summarizer.switch_to_huggingface()
    # Keep chat on OpenAI for better quality
    return {
        "message": "Enabled cost-optimized mode",
        "changes": {
            "embeddings": "Hugging Face",
            "summarization": "Hugging Face", 
            "chat": "OpenAI (kept for quality)"
        }
    }

@router.post("/config/quality-optimized")
async def enable_quality_optimized_mode():
    """Enable quality-optimized mode (prefer OpenAI)"""
    embedder.switch_to_openai()
    summarizer.switch_to_openai()
    chat_service.switch_to_openai()
    return {
        "message": "Enabled quality-optimized mode",
        "changes": {
            "embeddings": "OpenAI",
            "summarization": "OpenAI",
            "chat": "OpenAI"
        }
    }

@router.post("/config/set-openai-key")
async def set_openai_key(api_key: str):
    """Set OpenAI API key (for testing purposes)"""
    import os
    os.environ["OPENAI_API_KEY"] = api_key
    return {
        "message": "OpenAI API key set successfully",
        "key_preview": api_key[:10] + "...",
        "status": "configured"
    }

@router.get("/config/test-ai")
async def test_ai_services():
    """Test AI services to ensure they're working"""
    openai_key = os.getenv("OPENAI_API_KEY", "")
    openai_configured = bool(openai_key) and not openai_key.startswith("sk-proj-...")
    
    test_results = {
        "openai_api_key_valid": openai_configured,
        "summarization_test": "Not tested",
        "embedding_test": "Not tested"
    }
    
    if openai_configured:
        try:
            # Test summarization
            test_summary = summarizer.summarize_and_extract_tags(
                "Test Article", 
                "This is a test article about artificial intelligence and machine learning."
            )
            test_results["summarization_test"] = "Working" if test_summary.get("model_used") == "gpt-4" else "Fallback mode"
            
            # Test embedding
            test_embedding = embedder.embed_text("Test text")
            test_results["embedding_test"] = "Working" if len(test_embedding) > 0 else "Failed"
            
        except Exception as e:
            test_results["summarization_test"] = f"Error: {str(e)}"
            test_results["embedding_test"] = f"Error: {str(e)}"
    
    return test_results 