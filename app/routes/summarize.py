from fastapi import APIRouter, HTTPException
from app.db.models import NoteCreate, SummarizeResponse
from app.db.notes_db import save_note, check_url_exists, get_note
from app.services.scraper import scraper
from app.services.summarizer import summarizer
from app.services.embedder import embedder
from app.services.vector_store import vector_store
from datetime import datetime

router = APIRouter()

@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_url(note_request: NoteCreate):
    """
    Summarize content from a URL and store it as a note
    """
    try:
        url = note_request.url.strip()
        if not url:
            raise HTTPException(status_code=400, detail="URL is required")
        
        # Check if URL already exists
        existing_note_id = check_url_exists(url)
        if existing_note_id:
            existing_note = get_note(existing_note_id)
            if existing_note:
                return SummarizeResponse(
                    id=existing_note.id,
                    title=existing_note.title,
                    summary=existing_note.summary,
                    tags=existing_note.tags,
                    url=existing_note.url,
                    created_at=existing_note.created_at
                )
        
        # Step 1: Scrape the article
        article_data = scraper.scrape_article(url)
        if not article_data:
            raise HTTPException(status_code=400, detail="Could not scrape content from the provided URL")
        
        title = article_data["title"]
        content = article_data["content"]
        
        if not content or len(content.strip()) < 100:
            raise HTTPException(status_code=400, detail="Insufficient content found at the provided URL")
        
        # Step 2: Summarize and extract tags
        print(f"Starting summarization for: {title}")
        print(f"Content length: {len(content)} characters")
        
        summary_data = summarizer.summarize_and_extract_tags(title, content)
        summary = summary_data["summary"]
        tags = summary_data["tags"]
        
        print(f"Summarization completed. Model used: {summary_data.get('model_used', 'unknown')}")
        print(f"Summary length: {len(summary)} characters")
        print(f"Tags extracted: {tags}")
        
        # Step 3: Generate embeddings
        embedding = embedder.embed_document(title, summary, content)
        
        # Step 4: Create note object
        from app.db.models import Note
        note = Note(
            title=title,
            url=url,
            summary=summary,
            tags=tags,
            embedding=embedding,
            created_at=datetime.now()
        )
        
        # Step 5: Save to SQLite
        note_id = save_note(note)
        
        # Step 6: Add to vector store
        metadata = {
            "title": title,
            "url": url,
            "tags": tags,
            "created_at": datetime.now().isoformat()
        }
        vector_store.add_document(note_id, embedding, metadata)
        
        return SummarizeResponse(
            id=note_id,
            title=title,
            summary=summary,
            tags=tags,
            url=url,
            created_at=datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in summarize endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/test-scrape")
async def test_scrape(url: str):
    """
    Test endpoint to check scraping functionality
    """
    try:
        result = scraper.scrape_article(url)
        if result:
            return {
                "success": True,
                "title": result["title"],
                "content_length": len(result["content"]),
                "content_preview": result["content"][:200] + "..."
            }
        else:
            return {"success": False, "error": "Could not scrape content"}
    except Exception as e:
        return {"success": False, "error": str(e)} 