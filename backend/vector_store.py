"""
Vector Store Module
Manages FAISS index for similarity search.
"""

import faiss
import numpy as np
import pickle
import os
from typing import List, Dict, Tuple


class VectorStore:
    """FAISS-based vector store for semantic search."""
    
    def __init__(self, embedding_dim: int, index_path: str = "faiss_index"):
        """
        Initialize the vector store.
        
        Args:
            embedding_dim: Dimension of embeddings
            index_path: Path to save/load the index
        """
        self.embedding_dim = embedding_dim
        self.index_path = index_path
        self.metadata_path = f"{index_path}_metadata.pkl"
        
        # Initialize FAISS index (L2 distance)
        self.index = faiss.IndexFlatL2(embedding_dim)
        
        # Store metadata for each vector
        self.metadata: List[Dict] = []
        
        # Load existing index if available
        self.load()
    
    def add_documents(self, embeddings: np.ndarray, metadata: List[Dict]):
        """
        Add documents to the vector store.
        
        Args:
            embeddings: Numpy array of embeddings (shape: [num_docs, embedding_dim])
            metadata: List of metadata dicts for each embedding
        """
        if len(embeddings) == 0:
            return
        
        # Ensure embeddings are float32
        embeddings = embeddings.astype('float32')
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Store metadata
        self.metadata.extend(metadata)
        
        print(f"Added {len(embeddings)} documents. Total: {self.index.ntotal}")
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            
        Returns:
            List of metadata dicts for top-k results with scores
        """
        if self.index.ntotal == 0:
            return []
        
        # Ensure query is the right shape and type
        query_embedding = query_embedding.astype('float32').reshape(1, -1)
        
        # Search
        k = min(k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding, k)
        
        # Prepare results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.metadata):
                result = self.metadata[idx].copy()
                result['score'] = float(distances[0][i])
                result['rank'] = i + 1
                results.append(result)
        
        return results
    
    def save(self):
        """Save the index and metadata to disk."""
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.index_path) if os.path.dirname(self.index_path) else '.', exist_ok=True)
            
            # Save FAISS index
            faiss.write_index(self.index, f"{self.index_path}.faiss")
            
            # Save metadata
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
            
            print(f"Index saved to {self.index_path}")
        except Exception as e:
            print(f"Error saving index: {e}")
    
    def load(self):
        """Load the index and metadata from disk."""
        try:
            if os.path.exists(f"{self.index_path}.faiss") and os.path.exists(self.metadata_path):
                # Load FAISS index
                self.index = faiss.read_index(f"{self.index_path}.faiss")
                
                # Load metadata
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                
                print(f"Loaded index with {self.index.ntotal} documents")
        except Exception as e:
            print(f"Could not load existing index: {e}")
    
    def clear(self):
        """Clear the index and metadata."""
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        self.metadata = []
        print("Index cleared")
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store."""
        return {
            'total_documents': self.index.ntotal,
            'embedding_dim': self.embedding_dim,
            'metadata_count': len(self.metadata)
        }
