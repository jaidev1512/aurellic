from fastapi import APIRouter
import os
from app.services.scraper import scraper, PDF_AVAILABLE, MODERN_PDF_AVAILABLE
from app.services.summarizer import summarizer
from app.services.embedder import embedder
from app.services.vector_store import vector_store
from app.db.notes_db import get_all_notes
from app.utils.clean_html import clean_html, extract_readable_content
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

router = APIRouter()

@router.get("/test/system-check")
async def system_check():
    """
    Comprehensive system check against the MVP checklist
    """
    checks = {
        "environment": {},
        "backend_files": {},
        "frontend_files": {},
        "dependencies": {},
        "functionality": {}
    }
    
    # Environment checks
    checks["environment"]["openai_api_key"] = bool(os.getenv("OPENAI_API_KEY"))
    checks["environment"]["huggingface_token"] = bool(os.getenv("HUGGINGFACE_API_TOKEN"))
    checks["environment"]["embed_model"] = os.getenv("EMBED_MODEL", "not set")
    checks["environment"]["gpt_model"] = os.getenv("GPT_MODEL", "not set")
    
    # Backend file structure checks
    import os.path
    backend_files = [
        "app/main.py",
        "app/routes/summarize.py", 
        "app/routes/chat.py",
        "app/routes/notes.py",
        "app/services/scraper.py",
        "app/services/summarizer.py",
        "app/services/embedder.py",
        "app/services/vector_store.py",
        "app/db/models.py",
        "app/db/notes_db.py",
        "app/utils/clean_html.py"
    ]
    
    for file_path in backend_files:
        checks["backend_files"][file_path] = os.path.exists(file_path)
    
    # Frontend file structure checks
    frontend_files = [
        "frontend/src/pages/HomePage.tsx",
        "frontend/src/pages/NotePage.tsx", 
        "frontend/src/components/NoteCard.tsx",
        "frontend/src/components/ChatBox.tsx",
        "frontend/src/components/Loader.tsx"
    ]
    
    for file_path in frontend_files:
        checks["frontend_files"][file_path] = os.path.exists(file_path)
    
    # Service functionality checks
    try:
        # Test scraper
        test_html = "<html><body><h1>Test</h1><p>This is test content.</p></body></html>"
        cleaned = clean_html(test_html)
        checks["functionality"]["html_cleaning"] = bool(cleaned and "Test" in cleaned)
        
        # Test embedder
        test_embedding = embedder.embed_text("test text")
        checks["functionality"]["embeddings"] = bool(test_embedding and len(test_embedding) > 0)
        
        # Test vector store
        vector_info = vector_store.get_collection_info()
        checks["functionality"]["vector_store"] = bool(vector_info)
        
        # Test database
        notes = get_all_notes()
        checks["functionality"]["database"] = True  # If no exception, it works
        
    except Exception as e:
        checks["functionality"]["error"] = str(e)
    
    # Overall system status
    all_env = all(checks["environment"].values())
    all_backend = all(checks["backend_files"].values())
    all_frontend = all(checks["frontend_files"].values())
    all_functionality = checks["functionality"].get("html_cleaning", False) and \
                       checks["functionality"].get("embeddings", False) and \
                       checks["functionality"].get("vector_store", False) and \
                       checks["functionality"].get("database", False)
    
    checks["overall_status"] = {
        "environment_ready": all_env,
        "backend_complete": all_backend,
        "frontend_complete": all_frontend,
        "functionality_working": all_functionality,
        "system_ready": all_env and all_backend and all_functionality
    }
    
    return checks

@router.get("/test/scraper")
async def test_scraper():
    """Test web scraping functionality"""
    test_url = "https://httpbin.org/html"  # Simple test HTML
    try:
        result = scraper.scrape_article(test_url)
        return {
            "success": bool(result),
            "result": result,
            "test_url": test_url
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "test_url": test_url
        }

@router.get("/test/scraper-pdf")
async def test_scraper_pdf():
    """Test PDF scraping functionality"""
    test_url = "https://www.ed.gov/sites/ed/files/documents/ai-report/ai-report.pdf"
    try:
        result = scraper.scrape_article(test_url)
        return {
            "success": bool(result),
            "title": result.get("title", "No title") if result else None,
            "content_length": len(result.get("content", "")) if result else 0,
            "content_preview": result.get("content", "")[:500] + "..." if result and result.get("content") else None,
            "test_url": test_url,
            "pdf_libraries": {
                "modern_pypdf": MODERN_PDF_AVAILABLE,
                "legacy_pypdf2": PDF_AVAILABLE
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "test_url": test_url,
            "pdf_libraries": {
                "modern_pypdf": MODERN_PDF_AVAILABLE,
                "legacy_pypdf2": PDF_AVAILABLE
            }
        }

@router.get("/test/pdf-summarization")
async def test_pdf_summarization():
    """Test complete PDF processing and summarization pipeline"""
    test_url = "https://www.ed.gov/sites/ed/files/documents/ai-report/ai-report.pdf"
    
    try:
        # Step 1: Scrape PDF
        print("Step 1: Scraping PDF...")
        article_data = scraper.scrape_article(test_url)
        if not article_data:
            return {"success": False, "error": "Could not scrape PDF"}
        
        title = article_data["title"]
        content = article_data["content"]
        
        print(f"PDF scraped successfully:")
        print(f"  Title: {title}")
        print(f"  Content length: {len(content)} characters")
        
        # Step 2: Test summarization
        print("Step 2: Testing summarization...")
        summary_data = summarizer.summarize_and_extract_tags(title, content)
        
        summary = summary_data["summary"]
        tags = summary_data["tags"]
        model_used = summary_data.get("model_used", "unknown")
        
        print(f"Summarization completed:")
        print(f"  Model used: {model_used}")
        print(f"  Summary length: {len(summary)} characters")
        print(f"  Tags: {tags}")
        
        # Step 3: Test embedding
        print("Step 3: Testing embedding...")
        embedding = embedder.embed_document(title, summary, content)
        
        print(f"Embedding generated:")
        print(f"  Embedding length: {len(embedding)}")
        
        return {
            "success": True,
            "pipeline": {
                "pdf_scraping": "Success",
                "summarization": f"Success ({model_used})",
                "embedding": "Success"
            },
            "results": {
                "title": title,
                "content_length": len(content),
                "summary_length": len(summary),
                "summary_preview": summary[:300] + "..." if len(summary) > 300 else summary,
                "tags": tags,
                "embedding_length": len(embedding)
            },
            "ai_status": {
                "openai_configured": model_used == "gpt-4",
                "fallback_used": model_used.startswith("fallback")
            }
        }
        
    except Exception as e:
        print(f"Error in PDF summarization test: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "test_url": test_url
        }

@router.get("/test/summarizer")
async def test_summarizer():
    """Test summarization functionality"""
    test_title = "Test Article"
    test_content = """
    This is a test article about artificial intelligence and machine learning.
    AI has revolutionized many industries including healthcare, finance, and technology.
    Machine learning algorithms can process vast amounts of data to identify patterns.
    The future of AI looks promising with continued research and development.
    Companies are investing heavily in AI to gain competitive advantages.
    """
    
    try:
        result = summarizer.summarize_and_extract_tags(test_title, test_content)
        return {
            "success": True,
            "result": result,
            "service_used": "HuggingFace" if summarizer.prefer_huggingface else "OpenAI"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@router.get("/test/embeddings")
async def test_embeddings():
    """Test embedding functionality"""
    test_text = "This is a test document about AI and machine learning technologies."
    
    try:
        # Test text embedding
        embedding = embedder.embed_text(test_text)
        
        # Test document embedding
        doc_embedding = embedder.embed_document(
            "Test Title",
            "Test summary of the document",
            test_text
        )
        
        return {
            "success": True,
            "text_embedding_length": len(embedding),
            "doc_embedding_length": len(doc_embedding),
            "embedding_dimension": embedder.get_embedding_dimension(),
            "service_used": "HuggingFace" if embedder.prefer_huggingface else "OpenAI"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@router.get("/test/end-to-end")
async def test_end_to_end():
    """
    Test complete end-to-end functionality:
    1. Scrape a test article
    2. Summarize it
    3. Generate embeddings
    4. Store in vector database
    5. Perform similarity search
    """
    try:
        # Mock article data for testing
        test_article = {
            "title": "Test Article About AI",
            "content": """
            Artificial Intelligence (AI) is transforming industries worldwide. 
            Machine learning algorithms enable computers to learn from data without explicit programming.
            Deep learning, a subset of ML, uses neural networks to process complex data.
            Natural Language Processing (NLP) helps machines understand human language.
            Computer vision allows AI to interpret and analyze visual information.
            AI applications include autonomous vehicles, medical diagnosis, and financial trading.
            """,
            "url": "https://test-article.com"
        }
        
        # Step 1: Summarize
        summary_result = summarizer.summarize_and_extract_tags(
            test_article["title"], 
            test_article["content"]
        )
        
        # Step 2: Generate embeddings
        embedding = embedder.embed_document(
            test_article["title"],
            summary_result["summary"],
            test_article["content"]
        )
        
        # Step 3: Test vector store
        test_id = "test-doc-123"
        metadata = {
            "title": test_article["title"],
            "url": test_article["url"],
            "tags": summary_result["tags"]
        }
        
        # Add to vector store
        vector_store.add_document(test_id, embedding, metadata)
        
        # Step 4: Test similarity search
        query_embedding = embedder.embed_query("What is machine learning?")
        similar_docs = vector_store.search_similar(query_embedding, top_k=3)
        
        # Cleanup test document
        vector_store.delete_document(test_id)
        
        return {
            "success": True,
            "steps": {
                "summarization": {
                    "summary_length": len(summary_result["summary"]),
                    "tags_count": len(summary_result["tags"]),
                    "tags": summary_result["tags"]
                },
                "embeddings": {
                    "embedding_length": len(embedding),
                    "dimension": embedder.get_embedding_dimension()
                },
                "vector_store": {
                    "document_added": True,
                    "search_results": len(similar_docs),
                    "document_removed": True
                }
            },
            "pipeline_working": True
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "pipeline_working": False
        } 

@router.get("/test/ai")
async def test_ai_services():
    """
    Test AI services and configuration
    """
    try:
        # Test API key
        api_key = os.getenv("OPENAI_API_KEY")
        api_key_status = "✅ Valid" if api_key else "❌ Missing"
        
        # Test summarizer
        summarizer_status = "✅ Ready" if summarizer.openai_client else "❌ No API Key"
        
        # Test embedder
        embedder_status = "✅ Ready" if embedder.openai_client else "❌ No API Key"
        
        # Test vector store
        collection_info = vector_store.get_collection_info()
        vector_store_status = f"✅ Ready ({collection_info['count']} documents)"
        
        # Test a simple embedding
        test_embedding = embedder.embed_text("test")
        embedding_test = "✅ Working" if test_embedding and test_embedding != [0.0] * 1536 else "❌ Failed"
        
        return {
            "status": "AI Services Test",
            "openai_api_key": api_key_status,
            "summarizer": summarizer_status,
            "embedder": embedder_status,
            "vector_store": vector_store_status,
            "embedding_test": embedding_test,
            "api_key_preview": f"{api_key[:20]}..." if api_key else "None"
        }
        
    except Exception as e:
        return {"error": str(e)}

@router.get("/test/rag")
async def test_rag_system():
    """
    Test RAG system with sample data
    """
    try:
        from app.routes.chat import chat_service
        
        # Get vector store info
        collection_info = vector_store.get_collection_info()
        
        # Test RAG capabilities
        rag_status = "✅ Ready" if chat_service.openai_client else "❌ No API Key"
        
        return {
            "status": "RAG System Test",
            "rag_service": rag_status,
            "vector_store_documents": collection_info["count"],
            "openai_configured": bool(chat_service.openai_client),
            "message": "RAG system is ready for intelligent queries" if chat_service.openai_client else "Configure OpenAI API key for full RAG functionality"
        }
        
    except Exception as e:
        return {"error": str(e)}

@router.post("/test/summarize")
async def test_summarization():
    """
    Test summarization with sample content
    """
    try:
        sample_title = "Test Article: The Future of Artificial Intelligence"
        sample_content = """
        Artificial Intelligence (AI) is rapidly transforming various industries and aspects of our daily lives. 
        From healthcare to transportation, AI technologies are being deployed to solve complex problems and improve efficiency.
        
        In healthcare, AI is being used for early disease detection, drug discovery, and personalized treatment plans. 
        Machine learning algorithms can analyze medical images with remarkable accuracy, often outperforming human radiologists.
        
        In transportation, autonomous vehicles are becoming a reality, with companies like Tesla, Waymo, and others 
        developing self-driving cars that could revolutionize how we travel.
        
        The education sector is also embracing AI, with adaptive learning platforms that personalize education 
        based on individual student needs and learning styles.
        
        However, the rapid advancement of AI also raises important questions about ethics, privacy, and job displacement. 
        As AI systems become more sophisticated, we must ensure they are developed and deployed responsibly.
        
        The future of AI holds tremendous promise, but it requires careful consideration of both its benefits and potential risks.
        """
        
        result = summarizer.summarize_and_extract_tags(sample_title, sample_content)
        
        return {
            "status": "Summarization Test",
            "title": sample_title,
            "result": result,
            "model_used": result.get("model_used", "unknown"),
            "summary_length": len(result.get("summary", "")),
            "tags_count": len(result.get("tags", []))
        }
        
    except Exception as e:
        return {"error": str(e)} 