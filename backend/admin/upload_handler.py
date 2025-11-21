import os
from typing import Dict
from rag.documents import DocumentParser
from rag.pipeline import RAGPipeline
from config import UPLOAD_DIR

async def upload_file(file_path: str, category: str):
    """Handle file upload and processing"""
    if category not in ["student", "teacher", "common"]:
        raise ValueError("Invalid category. Must be 'student', 'teacher', or 'common'")
    
    # Process document
    pipeline = RAGPipeline()
    
    # Add file metadata
    metadata = {
        "file_path": file_path,
        "category": category,
        "uploaded_at": str(os.path.getctime(file_path))
    }
    
    # Process and store in vector store
    pipeline.process_document(file_path, category, metadata)
    
    return {"message": "File processed successfully", "category": category}

def validate_file_extension(file_path: str) -> bool:
    """Validate file extension"""
    allowed_extensions = {'.pdf', '.txt', '.docx'}
    ext = os.path.splitext(file_path)[1].lower()
    return ext in allowed_extensions