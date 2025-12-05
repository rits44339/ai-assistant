import numpy as np
from typing import List, Union
import hashlib
import json

class SimpleEmbeddingManager:
    def __init__(self, embedding_dim: int = 384):
        self.embedding_dim = embedding_dim
        print("✅ Using simple hash-based embeddings")
    
    def get_embedding(self, text: Union[str, List[str]]) -> List[List[float]]:
        """Generate deterministic embeddings using hashing"""
        if isinstance(text, str):
            text = [text]
        
        embeddings = []
        for t in text:
            # Create a deterministic hash-based embedding
            hash_obj = hashlib.sha256(t.encode())
            hash_bytes = hash_obj.digest()
            
            # Convert hash to deterministic vector
            vector = []
            for i in range(self.embedding_dim):
                # Use bytes to create deterministic float values
                byte_idx = i % len(hash_bytes)
                val = hash_bytes[byte_idx] / 255.0
                vector.append(float(val))
            
            # Normalize the vector
            vec_array = np.array(vector)
            vec_array = vec_array / np.linalg.norm(vec_array)
            
            embeddings.append(vec_array.tolist())
        
        return embeddings
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity"""
        try:
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            # Ensure vectors are normalized
            vec1 = vec1 / np.linalg.norm(vec1)
            vec2 = vec2 / np.linalg.norm(vec2)
            
            similarity = np.dot(vec1, vec2)
            return float(max(0, min(1, similarity)))  # Clamp between 0 and 1
        except:
            return 0.0