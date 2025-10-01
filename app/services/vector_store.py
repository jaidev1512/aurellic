# Simple in-memory vector store for testing (no chromadb dependency)
import json
import math
from typing import List, Dict, Any
import os

class VectorStore:
    def __init__(self):
        # In-memory storage for vectors and metadata
        self.vectors = {}  # {doc_id: embedding}
        self.metadata = {}  # {doc_id: metadata}
        
        # Try to load from file if exists
        self.storage_file = "simple_vectors.json"
        self._load_from_file()
    
    def _save_to_file(self):
        """Save vectors to file for persistence"""
        try:
            data = {
                "vectors": self.vectors,
                "metadata": self.metadata
            }
            with open(self.storage_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Could not save vectors: {e}")
    
    def _load_from_file(self):
        """Load vectors from file"""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r') as f:
                    data = json.load(f)
                    self.vectors = data.get("vectors", {})
                    self.metadata = data.get("metadata", {})
                print(f"Loaded {len(self.vectors)} vectors from storage")
        except Exception as e:
            print(f"Could not load vectors: {e}")
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            # Dot product
            dot_product = sum(a * b for a, b in zip(vec1, vec2))
            
            # Magnitudes
            mag1 = math.sqrt(sum(a * a for a in vec1))
            mag2 = math.sqrt(sum(a * a for a in vec2))
            
            if mag1 == 0 or mag2 == 0:
                return 0
            
            return dot_product / (mag1 * mag2)
        except:
            return 0
    
    def add_document(self, note_id: str, embedding: List[float], metadata: Dict[str, Any]):
        """
        Add a document embedding to the vector store
        """
        try:
            self.vectors[note_id] = embedding
            self.metadata[note_id] = metadata
            self._save_to_file()
            print(f"Added document {note_id} to vector store")
            return True
        except Exception as e:
            print(f"Error adding document to vector store: {str(e)}")
            return False
    
    def search_similar(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents using embedding similarity
        Returns list of {"id": str, "distance": float, "metadata": dict}
        """
        try:
            similarities = []
            
            for doc_id, doc_embedding in self.vectors.items():
                similarity = self._cosine_similarity(query_embedding, doc_embedding)
                similarities.append({
                    "id": doc_id,
                    "distance": 1 - similarity,  # Convert similarity to distance
                    "metadata": self.metadata.get(doc_id, {})
                })
            
            # Sort by similarity (lower distance = higher similarity)
            similarities.sort(key=lambda x: x["distance"])
            
            return similarities[:top_k]
            
        except Exception as e:
            print(f"Error searching vector store: {str(e)}")
            return []
    
    def update_document(self, note_id: str, embedding: List[float], metadata: Dict[str, Any]):
        """
        Update an existing document in the vector store
        """
        try:
            self.vectors[note_id] = embedding
            self.metadata[note_id] = metadata
            self._save_to_file()
            return True
        except Exception as e:
            print(f"Error updating document in vector store: {str(e)}")
            return False
    
    def delete_document(self, note_id: str):
        """
        Delete a document from the vector store
        """
        try:
            if note_id in self.vectors:
                del self.vectors[note_id]
            if note_id in self.metadata:
                del self.metadata[note_id]
            self._save_to_file()
            return True
        except Exception as e:
            print(f"Error deleting document from vector store: {str(e)}")
            return False
    
    def get_collection_info(self):
        """
        Get information about the collection
        """
        try:
            return {
                "count": len(self.vectors),
                "name": "simple_vectors"
            }
        except Exception as e:
            print(f"Error getting collection info: {str(e)}")
            return {"count": 0, "name": "simple_vectors"}

# Global vector store instance
vector_store = VectorStore() 