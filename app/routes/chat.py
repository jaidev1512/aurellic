from fastapi import APIRouter, HTTPException
from app.db.models import ChatQuery, ChatResponse, NoteResponse
from app.db.notes_db import get_note
from app.services.embedder import embedder
from app.services.vector_store import vector_store
import openai
import os
import requests
from typing import List, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

router = APIRouter()

class ChatService:
    def __init__(self):
        # Get API key with better error handling
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("⚠️  WARNING: OPENAI_API_KEY not found in environment variables")
            self.openai_client = None
        else:
            print(f"✅ OpenAI API key loaded for chat: {api_key[:20]}...")
            self.openai_client = openai.OpenAI(api_key=api_key)
    
    def generate_intelligent_rag_response(self, query: str, relevant_notes: List[NoteResponse]) -> Optional[str]:
        """
        Generate an intelligent response using advanced RAG with reasoning
        """
        try:
            if not self.openai_client:
                return self.generate_simple_response(query, relevant_notes)
            
            # Prepare rich context from relevant notes
            context_parts = []
            for i, note in enumerate(relevant_notes, 1):
                context_part = f"""DOCUMENT {i}:
Title: {note.title}
URL: {note.url}
Tags: {', '.join(note.tags)}
Content Summary: {note.summary}
---"""
                context_parts.append(context_part)
            
            context = "\n".join(context_parts)
            
            # Advanced RAG prompt with reasoning
            system_prompt = """You are Aurelic, an intelligent AI assistant that helps users understand and work with their personal knowledge base. You have access to the user's saved documents and notes.

Your capabilities:
- Analyze and synthesize information from multiple sources
- Provide detailed, well-reasoned answers
- Connect insights across different documents
- Ask clarifying questions when needed
- Provide actionable insights and recommendations
- Cite specific sources when making claims

Always be helpful, thorough, and insightful in your responses."""

            user_prompt = f"""Based on the following documents from the user's knowledge base, please provide a comprehensive and intelligent answer to their question.

DOCUMENTS:
{context}

USER QUESTION: {query}

Please provide a response that:
1. Directly addresses the user's question using information from the documents
2. Synthesizes insights from multiple sources when relevant
3. Provides specific examples or quotes from the documents
4. Offers additional insights or connections the user might find valuable
5. Cites which documents you're referencing (e.g., "According to Document 1...")
6. If the documents don't fully answer the question, acknowledge this and suggest what additional information might be helpful

Make your response detailed, well-structured, and genuinely useful to the user."""

            response = self.openai_client.chat.completions.create(
                model=os.getenv("GPT_MODEL", "gpt-4"),
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=1000,
                temperature=0.3,
                top_p=0.9
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error generating intelligent RAG response: {str(e)}")
            return self.generate_simple_response(query, relevant_notes)
    
    def generate_analytical_response(self, query: str, relevant_notes: List[NoteResponse]) -> Optional[str]:
        """
        Generate an analytical response for complex queries
        """
        try:
            if not self.openai_client:
                return None
            
            # Prepare analytical context
            context = "\n\n".join([
                f"Document: {note.title}\nSummary: {note.summary}\nTags: {', '.join(note.tags)}"
                for note in relevant_notes
            ])
            
            analytical_prompt = f"""You are an expert analyst. Analyze the following documents and provide insights about: {query}

DOCUMENTS:
{context}

Please provide:
1. Key findings and patterns
2. Connections between different documents
3. Implications and conclusions
4. Potential areas for further exploration
5. Recommendations based on the analysis

Be analytical, thorough, and insightful."""

            response = self.openai_client.chat.completions.create(
                model=os.getenv("GPT_MODEL", "gpt-4"),
                messages=[
                    {"role": "system", "content": "You are an expert analyst specializing in synthesizing information from multiple sources."},
                    {"role": "user", "content": analytical_prompt}
                ],
                max_tokens=800,
                temperature=0.2
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error generating analytical response: {str(e)}")
            return None
    
    def generate_simple_response(self, query: str, relevant_notes: List[NoteResponse]) -> str:
        """
        Generate a simple response when AI services fail
        """
        if not relevant_notes:
            return "I don't have any relevant notes to answer your question. Try adding some articles or content first!"
        
        # Create a more detailed response from note information
        response = f"Based on your saved notes, here's what I found related to your question:\n\n"
        
        for i, note in enumerate(relevant_notes[:3], 1):
            response += f"**{i}. {note.title}**\n"
            response += f"   {note.summary}\n"
            response += f"   Tags: {', '.join(note.tags)}\n"
            response += f"   Source: {note.url}\n\n"
        
        if len(relevant_notes) > 3:
            response += f"... and {len(relevant_notes) - 3} more relevant documents.\n\n"
        
        response += f"This information comes from {len(relevant_notes)} relevant note(s) in your collection. For more detailed AI-powered analysis, please ensure your OpenAI API key is properly configured."
        
        return response
    
    def generate_rag_response(self, query: str, relevant_notes: List[NoteResponse]) -> str:
        """
        Main method to generate RAG response with fallbacks
        """
        # Try intelligent RAG first
        intelligent_response = self.generate_intelligent_rag_response(query, relevant_notes)
        if intelligent_response:
            return intelligent_response
        
        # Try analytical response for complex queries
        if any(word in query.lower() for word in ['analyze', 'compare', 'pattern', 'trend', 'insight']):
            analytical_response = self.generate_analytical_response(query, relevant_notes)
            if analytical_response:
                return analytical_response
        
        # Fallback to simple response
        return self.generate_simple_response(query, relevant_notes)

chat_service = ChatService()

@router.post("/chat", response_model=ChatResponse)
async def chat_with_memory(chat_query: ChatQuery):
    """
    Chat with your memory using RAG
    """
    try:
        query = chat_query.query.strip()
        if not query:
            raise HTTPException(status_code=400, detail="Query is required")
        
        # Step 1: Generate embedding for the query
        query_embedding = embedder.embed_query(query)
        
        # Step 2: Search for similar notes in vector store
        similar_docs = vector_store.search_similar(query_embedding, top_k=5)
        
        # Step 3: Retrieve full note data for relevant documents
        relevant_notes = []
        for doc in similar_docs:
            note = get_note(doc["id"])
            if note:
                relevant_notes.append(note)
        
        # Step 4: Generate response using RAG
        if relevant_notes:
            answer = chat_service.generate_rag_response(query, relevant_notes)
        else:
            answer = "I don't have any relevant notes to answer your question. Try adding some articles or content first!"
        
        return ChatResponse(
            answer=answer,
            sources=relevant_notes[:3]  # Return top 3 sources
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/chat/test")
async def test_chat():
    """
    Test endpoint for chat functionality
    """
    try:
        # Get vector store info
        collection_info = vector_store.get_collection_info()
        
        return {
            "message": "Chat service is running",
            "vector_store_count": collection_info["count"],
            "openai_configured": bool(os.getenv("OPENAI_API_KEY")),
            "huggingface_configured": bool(os.getenv("HUGGINGFACE_API_TOKEN")),
            "embedding_dimension": embedder.get_embedding_dimension()
        }
    except Exception as e:
        return {"error": str(e)} 