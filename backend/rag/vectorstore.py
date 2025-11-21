import faiss
import numpy as np
import pickle
import os
from typing import List, Tuple
from config import (
    STUDENT_INDEX_PATH, TEACHER_INDEX_PATH, COMMON_INDEX_PATH,
    VECTOR_STORE_DIR
)

class VectorStore:
    def __init__(self, index_path: str):
        self.index_path = index_path
        self.doc_store_path = index_path.replace('.index', '_docs.pkl')
        self.metadata_store_path = index_path.replace('.index', '_meta.pkl')
        
        # Create directory if it doesn't exist
        os.makedirs(VECTOR_STORE_DIR, exist_ok=True)
        
        self.index = None
        self.documents = []
        self.metadata = []
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Load existing index or create new one"""
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.doc_store_path, 'rb') as f:
                self.documents = pickle.load(f)
            with open(self.metadata_store_path, 'rb') as f:
                self.metadata = pickle.load(f)
        else:
            # Create empty index (dimension will be set when first embedding is added)
            self.index = None
            self.documents = []
            self.metadata = []
    
    def add_embeddings(self, embeddings: np.ndarray, documents: List[str], metadata: List[dict] = None):
        """Add embeddings to the index"""
        if metadata is None:
            metadata = [{}] * len(documents)
        
        if self.index is None:
            # Create index with proper dimension
            dim = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dim)  # Inner product (cosine similarity)
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        self.index.add(embeddings.astype('float32'))
        self.documents.extend(documents)
        self.metadata.extend(metadata)
        
        # Save to disk
        self.save()
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> Tuple[List[str], List[dict], List[float]]:
        """Search for similar documents"""
        if self.index is None or self.index.ntotal == 0:
            return [], [], []
        
        # Normalize query embedding
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        faiss.normalize_L2(query_embedding)
        
        scores, indices = self.index.search(query_embedding, k)
        
        # Filter out invalid indices
        valid_indices = [i for i in indices[0] if i < len(self.documents) and i >= 0]
        valid_scores = [scores[0][i] for i in range(len(indices[0])) if i < len(scores[0]) and indices[0][i] < len(self.documents)]
        
        results = [self.documents[i] for i in valid_indices]
        metadatas = [self.metadata[i] for i in valid_indices]
        scores = valid_scores
        
        return results, metadatas, scores
    
    def save(self):
        """Save index and documents to disk"""
        faiss.write_index(self.index, self.index_path)
        with open(self.doc_store_path, 'wb') as f:
            pickle.dump(self.documents, f)
        with open(self.metadata_store_path, 'wb') as f:
            pickle.dump(self.metadata, f)
    
    def delete_all(self):
        """Delete all documents from index"""
        self.index = None
        self.documents = []
        self.metadata = []
        self.save()

class MultiRoleVectorStore:
    def __init__(self):
        self.student_store = VectorStore(STUDENT_INDEX_PATH)
        self.teacher_store = VectorStore(TEACHER_INDEX_PATH)
        self.common_store = VectorStore(COMMON_INDEX_PATH)
    
    def add_to_store(self, role: str, embeddings: np.ndarray, documents: List[str], metadata: List[dict] = None):
        """Add documents to specific role store"""
        if role == "student":
            self.student_store.add_embeddings(embeddings, documents, metadata)
        elif role == "teacher":
            self.teacher_store.add_embeddings(embeddings, documents, metadata)
        elif role == "common":
            self.common_store.add_embeddings(embeddings, documents, metadata)
    
    def search_by_role(self, role: str, query_embedding: np.ndarray, k: int = 5) -> Tuple[List[str], List[dict], List[float]]:
        """Search documents based on user role"""
        all_results = []
        all_metadata = []
        all_scores = []
        
        if role in ["student", "teacher", "admin"]:
            # Student can access student + common
            if role == "student":
                stores_to_search = [self.student_store, self.common_store]
            # Teacher can access teacher + common
            elif role == "teacher":
                stores_to_search = [self.teacher_store, self.common_store]
            # Admin can access all
            else:  # admin
                stores_to_search = [self.student_store, self.teacher_store, self.common_store]
            
            for store in stores_to_search:
                results, metadata, scores = store.search(query_embedding, k)
                all_results.extend(results)
                all_metadata.extend(metadata)
                all_scores.extend(scores)
        
        # Sort by score and return top k
        if all_scores:
            # Sort by scores in descending order
            sorted_indices = sorted(range(len(all_scores)), key=lambda i: all_scores[i], reverse=True)
            sorted_results = [all_results[i] for i in sorted_indices[:k]]
            sorted_metadata = [all_metadata[i] for i in sorted_indices[:k]]
            sorted_scores = [all_scores[i] for i in sorted_indices[:k]]
            return sorted_results, sorted_metadata, sorted_scores
        
        return [], [], []