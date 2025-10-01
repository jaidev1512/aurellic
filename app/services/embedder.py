import openai
import os
from typing import List, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TextEmbedder:
    def __init__(self):
        # Get API key with better error handling
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("⚠️  WARNING: OPENAI_API_KEY not found for embeddings")
            self.openai_client = None
        else:
            print(f"✅ OpenAI API key loaded for embeddings: {api_key[:20]}...")
            self.openai_client = openai.OpenAI(api_key=api_key)
        
        self.openai_model = os.getenv("EMBED_MODEL", "text-embedding-3-small")
        
        # For now, use only OpenAI (Hugging Face can be added later)
        self.prefer_huggingface = False
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embeddings using OpenAI
        """
        try:
            if not self.openai_client:
                print("⚠️  Cannot generate embeddings: OpenAI API key not configured")
                return [0.0] * 1536
            
            # Truncate text if too long (OpenAI has token limits)
            text = text[:8000]  # Rough character limit
            
            response = self.openai_client.embeddings.create(
                model=self.openai_model,
                input=text
            )
            
            return response.data[0].embedding
            
        except Exception as e:
            print(f"Error generating embeddings: {str(e)}")
            # Return a zero vector as fallback
            return [0.0] * 1536  # text-embedding-3-small returns 1536-dimensional vectors
    
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embeddings for search queries
        """
        return self.embed_text(query)
    
    def embed_document(self, title: str, summary: str, content: str = "") -> List[float]:
        """
        Generate embeddings for documents (combines title, summary, and content)
        """
        # Combine title, summary and content for better semantic representation
        combined_text = f"Title: {title}\n\nSummary: {summary}"
        if content:
            # Limit content based on the model being used
            max_content = 1000 if self.prefer_huggingface else 2000
            combined_text += f"\n\nContent: {content[:max_content]}"
        
        return self.embed_text(combined_text)
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings"""
        return 1536  # OpenAI text-embedding-3-small dimension

# Global embedder instance
embedder = TextEmbedder() 