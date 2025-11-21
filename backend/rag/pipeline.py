from rag.embed import EmbeddingModel
from rag.vectorstore import MultiRoleVectorStore
from rag.documents import DocumentParser, TextChunker
from typing import List, Dict
import numpy as np

class RAGPipeline:
    def __init__(self):
        self.embedding_model = EmbeddingModel()
        self.vector_store = MultiRoleVectorStore()
        self.parser = DocumentParser()
        self.chunker = TextChunker()
    
    def process_document(self, file_path: str, role: str, metadata: Dict = None):
        """Process and store document in vector store"""
        if metadata is None:
            metadata = {}
        
        # Parse document
        text = self.parser.parse_file(file_path)
        
        # Chunk text
        chunks = self.chunker.chunk_text(text)
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(chunks)
        
        # Add to vector store
        self.vector_store.add_to_store(role, embeddings, chunks, [metadata] * len(chunks))
    
    def retrieve_context(self, query: str, role: str, k: int = 5) -> List[Dict]:
        """Retrieve relevant context for query"""
        query_embedding = self.embedding_model.encode_single(query)
        results, metadata, scores = self.vector_store.search_by_role(role, query_embedding, k)
        
        context = []
        for i, (doc, meta, score) in enumerate(zip(results, metadata, scores)):
            context.append({
                "content": doc,
                "metadata": meta,
                "similarity_score": float(score),
                "rank": i + 1
            })
        
        return context
    
    def generate_response(self, query: str, context: List[Dict]) -> str:
        """Generate response using context"""
        # In a real implementation, this would call your SLM
        # For now, return a simple response
        context_text = " ".join([doc["content"] for doc in context[:3]])  # Use top 3
        
        response = f"Based on the provided context: {context_text[:500]}... Answer: This is a sample response for query: {query}"
        return response
    
    def query(self, query: str, role: str) -> Dict:
        """Complete RAG query pipeline"""
        context = self.retrieve_context(query, role)
        response = self.generate_response(query, context)
        
        return {
            "answer": response,
            "context": context,
            "query": query,
            "role": role
        }