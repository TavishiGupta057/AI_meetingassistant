"""Embeddings and RAG retrieval handler"""
import logging
import json
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
from config.settings import settings
from backend.llm_handler import get_llm_client

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Embedding model handler"""
    
    def __init__(self):
        self.model = None
        self.initialize()
    
    def initialize(self):
        """Initialize embedding model"""
        try:
            from sentence_transformers import SentenceTransformer
            
            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info(f"✓ Embedding model loaded")
        except Exception as e:
            logger.error(f"✗ Failed to initialize embedding model: {e}")
            raise
    
    def embed_text(self, text: str) -> List[float]:
        """
        Embed text to vector
        
        Args:
            text: Text to embed
            
        Returns:
            embedding: Embedding vector as list
        """
        try:
            embedding = self.model.encode(text, convert_to_tensor=False)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"✗ Error embedding text: {e}")
            raise
    
    def embed_texts(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Embed multiple texts
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            
        Returns:
            embeddings: List of embedding vectors
        """
        try:
            embeddings = self.model.encode(texts, batch_size=batch_size, convert_to_tensor=False)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"✗ Error embedding texts: {e}")
            raise


class FAISSIndex:
    """FAISS vector index handler"""
    
    def __init__(self):
        self.index = None
        self.metadata = []
        self.embedding_dim = settings.EMBEDDING_DIMENSION
        self.index_path = settings.FAISS_INDEX_PATH
        self.metadata_path = settings.FAISS_METADATA_PATH
        self.initialize()
    
    def initialize(self):
        """Initialize FAISS index"""
        try:
            import faiss
            
            # Try to load existing index
            if Path(self.index_path).exists():
                logger.info(f"Loading existing FAISS index: {self.index_path}")
                self.index = faiss.read_index(self.index_path)
                
                # Load metadata
                if Path(self.metadata_path).exists():
                    with open(self.metadata_path, 'rb') as f:
                        self.metadata = pickle.load(f)
                
                logger.info(f"✓ Loaded FAISS index with {self.index.ntotal} vectors")
            else:
                # Create new index
                logger.info(f"Creating new FAISS index")
                self.index = faiss.IndexFlatL2(self.embedding_dim)
                self.metadata = []
                logger.info(f"✓ Created FAISS index")
        
        except Exception as e:
            logger.error(f"✗ Failed to initialize FAISS index: {e}")
            raise
    
    def add_vectors(self, vectors: np.ndarray, metadata: List[Dict]) -> List[int]:
        """
        Add vectors to index
        
        Args:
            vectors: Numpy array of shape (n, embedding_dim)
            metadata: List of metadata dictionaries
            
        Returns:
            indices: List of indices assigned to the vectors
        """
        try:
            vectors = np.array(vectors, dtype=np.float32)
            start_idx = self.index.ntotal
            
            self.index.add(vectors)
            self.metadata.extend(metadata)
            
            indices = list(range(start_idx, start_idx + len(vectors)))
            logger.info(f"✓ Added {len(vectors)} vectors to FAISS index")
            
            return indices
        
        except Exception as e:
            logger.error(f"✗ Error adding vectors to FAISS: {e}")
            raise
    
    def search(self, query_vector: np.ndarray, top_k: int = 5) -> Tuple[np.ndarray, np.ndarray]:
        """
        Search for similar vectors
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of top results to return
            
        Returns:
            distances: Distances to top_k results
            indices: Indices of top_k results
        """
        try:
            query_vector = np.array([query_vector], dtype=np.float32)
            distances, indices = self.index.search(query_vector, top_k)
            return distances[0], indices[0]
        
        except Exception as e:
            logger.error(f"✗ Error searching FAISS index: {e}")
            raise
    
    def get_metadata(self, indices: List[int]) -> List[Dict]:
        """
        Get metadata for given indices
        
        Args:
            indices: List of vector indices
            
        Returns:
            metadata: List of metadata dictionaries
        """
        result = []
        for idx in indices:
            if 0 <= idx < len(self.metadata):
                result.append(self.metadata[idx])
        return result
    
    def save(self):
        """Save index and metadata to disk"""
        try:
            import faiss
            
            Path(self.index_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Save index
            faiss.write_index(self.index, self.index_path)
            
            # Save metadata
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
            
            logger.info(f"✓ Saved FAISS index to {self.index_path}")
        
        except Exception as e:
            logger.error(f"✗ Error saving FAISS index: {e}")
            raise


# Global instances
_embedding_model = None
_faiss_index = None


def get_embedding_model() -> EmbeddingModel:
    """Get or create embedding model"""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = EmbeddingModel()
    return _embedding_model


def get_faiss_index() -> FAISSIndex:
    """Get or create FAISS index"""
    global _faiss_index
    if _faiss_index is None:
        _faiss_index = FAISSIndex()
    return _faiss_index


def add_to_index(text: str, meeting_id: int, metadata: Dict = None) -> int:
    """
    Add text to embedding and FAISS index
    
    Args:
        text: Text to embed and index
        meeting_id: Meeting ID for metadata
        metadata: Additional metadata
        
    Returns:
        index_id: Index ID in FAISS
    """
    try:
        # Get embedding
        embedding_model = get_embedding_model()
        embedding = embedding_model.embed_text(text)
        
        # Prepare metadata
        meta = {
            'text': text,
            'meeting_id': meeting_id,
            'metadata': metadata or {}
        }
        
        # Add to FAISS
        faiss_index = get_faiss_index()
        indices = faiss_index.add_vectors([embedding], [meta])
        
        # Save index
        faiss_index.save()
        
        return indices[0]
    
    except Exception as e:
        logger.error(f"✗ Error adding to index: {e}")
        raise


def search_similar(query: str, top_k: int = 5, meeting_id: int = None) -> List[Dict]:
    """
    Search for similar documents
    
    Args:
        query: Search query
        top_k: Number of results to return
        meeting_id: Optional meeting ID to filter by
        
    Returns:
        results: List of search results with text, similarity, and metadata
    """
    try:
        logger.info(f"Searching for similar documents: {query[:50]}...")
        
        # Get query embedding
        embedding_model = get_embedding_model()
        query_embedding = embedding_model.embed_text(query)
        
        # Search FAISS
        faiss_index = get_faiss_index()
        distances, indices = faiss_index.search(query_embedding, top_k * 2)  # Get more to filter
        
        # Get metadata and build results
        results = []
        metadata_list = faiss_index.get_metadata(indices.tolist())
        
        for distance, idx, meta in zip(distances, indices, metadata_list):
            if meta is None:
                continue
            
            # Filter by meeting if specified
            if meeting_id and meta.get('meeting_id') != meeting_id:
                continue
            
            # Convert distance to similarity score (L2 distance)
            similarity = 1 / (1 + distance)
            
            if similarity >= settings.RAG_SIMILARITY_THRESHOLD:
                results.append({
                    'text': meta.get('text', ''),
                    'meeting_id': meta.get('meeting_id'),
                    'similarity_score': float(similarity),
                    'metadata': meta.get('metadata', {}),
                    'faiss_index': int(idx)
                })
        
        logger.info(f"✓ Found {len(results)} relevant documents")
        return results[:top_k]
    
    except Exception as e:
        logger.error(f"✗ Error searching documents: {e}")
        return []


def generate_rag_response(query: str, retrieved_documents: List[Dict]) -> str:
    """
    Generate response using RAG
    
    Args:
        query: User query
        retrieved_documents: Retrieved documents from similarity search
        
    Returns:
        response: Generated response
    """
    try:
        logger.info("Generating RAG response...")
        
        # Format context from retrieved documents
        context = "\n\n".join([
            f"Source: Meeting {doc['meeting_id']}\n{doc['text']}"
            for doc in retrieved_documents
        ])
        
        if not context:
            return "I couldn't find relevant information to answer your question."
        
        prompt = f"""Based on the following meeting transcripts and information, answer the user's question.
If the answer is not in the provided context, say so clearly.

CONTEXT:
{context}

USER QUESTION:
{query}

ANSWER:
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.7, max_tokens=1024)
        
        logger.info("✓ RAG response generated")
        return response
    
    except Exception as e:
        logger.error(f"✗ Error generating RAG response: {e}")
        return "Unable to generate response at this time."
