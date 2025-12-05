import chromadb
from typing import List, Dict, Any
import uuid
import json
import config

class VectorStore:
    def __init__(self):
        self.client = None
        self.collection = None
        self.initialize()
    
    def initialize(self):
        """Initialize ChromaDB"""
        try:
            # Create persistent client
            self.client = chromadb.PersistentClient(
                path=config.APP_CONFIG['persist_directory']
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="chat_conversations",
                metadata={"hnsw:space": "cosine"}
            )
            
            print("✅ Vector store initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing vector store: {e}")
            # Try ephemeral as fallback
            try:
                self.client = chromadb.EphemeralClient()
                self.collection = self.client.create_collection(
                    name="chat_conversations"
                )
                print("✅ Using ephemeral vector store")
            except Exception as e2:
                print(f"❌ Even ephemeral failed: {e2}")
                self.collection = None
    
    def add_conversation(self, text: str, metadata: Dict = None):
        """Add conversation to vector store"""
        if self.collection is None:
            return None
        
        try:
            conversation_id = str(uuid.uuid4())
            
            if metadata is None:
                metadata = {}
            
            metadata['timestamp'] = str(uuid.uuid4())[:8]
            
            self.collection.add(
                ids=[conversation_id],
                documents=[text],
                metadatas=[metadata]
            )
            
            return conversation_id
        except Exception as e:
            print(f"❌ Error adding to vector store: {e}")
            return None
    
    def search_similar(self, query: str, n_results: int = 5):
        """Search for similar conversations"""
        if self.collection is None:
            return []
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                include=["metadatas", "documents", "distances"]
            )
            
            similar_items = []
            if results['ids'] and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    distance = results['distances'][0][i]
                    similarity = max(0, 1.0 - distance)  # Convert to similarity
                    
                    similar_items.append({
                        'id': results['ids'][0][i],
                        'text': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'similarity': similarity
                    })
            
            return similar_items
        except Exception as e:
            print(f"❌ Error searching vector store: {e}")
            return []
    
    def get_all(self):
        """Get all conversations"""
        if self.collection is None:
            return []
        
        try:
            return self.collection.get()
        except Exception as e:
            print(f"❌ Error getting all items: {e}")
            return []
    
    def clear_all(self):
        """Clear all conversations"""
        if self.collection is None:
            return False
        
        try:
            all_items = self.collection.get()
            if all_items['ids']:
                self.collection.delete(ids=all_items['ids'])
            return True
        except Exception as e:
            print(f"❌ Error clearing vector store: {e}")
            return False