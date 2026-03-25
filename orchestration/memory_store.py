"""
ChromaDB-backed shared memory store for AI agent knowledge.
Provides RAG-powered semantic search for decision support.
"""

import os
from typing import Optional
from logs.logger import get_logger
from config.settings import settings

logger = get_logger("MemoryStore")


class MemoryStore:
    """
    Shared knowledge store using ChromaDB.
    Agents store and retrieve knowledge semantically.
    """
    
    def __init__(self):
        self.persist_dir = settings.storage.CHROMA_PERSIST_DIR
        os.makedirs(self.persist_dir, exist_ok=True)
        self.use_chroma = False
        self._fallback_store = {}  # dict fallback when chromadb not available
        
        try:
            import chromadb
            self.client = chromadb.PersistentClient(path=self.persist_dir)
            self.use_chroma = True
            logger.info(f"ChromaDB initialized at {self.persist_dir}")
        except Exception as e:
            logger.warning(f"ChromaDB not available: {e}. Using in-memory dict fallback.")
            self.client = None
    
    def _get_collection(self, collection_name: str):
        """Get or create a ChromaDB collection, or return fallback."""
        if self.use_chroma and self.client:
            return self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        # Return fallback namespace
        if collection_name not in self._fallback_store:
            self._fallback_store[collection_name] = []
        return None
    
    def store(self, content: str, metadata: Optional[dict] = None,
              collection_name: str = "default", doc_id: Optional[str] = None):
        """Store a piece of knowledge."""
        import uuid
        
        if not doc_id:
            doc_id = str(uuid.uuid4())[:12]
        meta = metadata or {}
        clean_meta = {k: str(v) for k, v in meta.items() if v is not None}
        
        collection = self._get_collection(collection_name)
        
        if collection is not None:
            try:
                collection.add(
                    documents=[content],
                    metadatas=[clean_meta],
                    ids=[doc_id],
                )
            except Exception as e:
                logger.error(f"Failed to store memory: {e}")
                return
        else:
            # Fallback: store in dict
            self._fallback_store.setdefault(collection_name, []).append({
                "id": doc_id, "content": content, "metadata": clean_meta
            })
        
        logger.info(f"Stored memory in '{collection_name}': {content[:60]}...")
    
    def query(self, query: str, collection_name: str = "default",
              n_results: int = 5) -> list[str]:
        """Query knowledge store using semantic search."""
        try:
            collection = self._get_collection(collection_name)
            
            if collection is not None:
                if collection.count() == 0:
                    return []
                results = collection.query(
                    query_texts=[query],
                    n_results=min(n_results, collection.count()),
                )
                documents = results.get("documents", [[]])[0]
            else:
                # Fallback: simple substring match
                items = self._fallback_store.get(collection_name, [])
                q_lower = query.lower()
                documents = [
                    item["content"] for item in items
                    if q_lower in item["content"].lower()
                ][:n_results]
                if not documents:
                    documents = [item["content"] for item in items[-n_results:]]
            
            logger.info(f"Recalled {len(documents)} memories for query: {query[:60]}")
            return documents
            
        except Exception as e:
            logger.error(f"Memory query failed: {e}")
            return []
    
    def get_all(self, collection_name: str = "default") -> list[dict]:
        """Get all documents from a collection."""
        try:
            collection = self._get_collection(collection_name)
            
            if collection is not None:
                results = collection.get()
                documents = []
                for i, doc in enumerate(results.get("documents", [])):
                    documents.append({
                        "id": results["ids"][i] if results.get("ids") else None,
                        "content": doc,
                        "metadata": results["metadatas"][i] if results.get("metadatas") else {},
                    })
                return documents
            else:
                return self._fallback_store.get(collection_name, [])
        except Exception as e:
            logger.error(f"Failed to get all memories: {e}")
            return []
    
    def clear_collection(self, collection_name: str):
        """Clear all data from a collection."""
        try:
            if self.use_chroma and self.client:
                self.client.delete_collection(collection_name)
            else:
                self._fallback_store.pop(collection_name, None)
            logger.info(f"Cleared collection: {collection_name}")
        except Exception as e:
            logger.error(f"Failed to clear collection: {e}")
