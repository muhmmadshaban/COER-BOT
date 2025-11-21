from fastapi import FastAPI, Depends, HTTPException, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from typing import Optional
import uvicorn
from datetime import datetime
import logging

from auth.jwt import create_access_token, verify_token
from auth.roles import get_current_user
from rag.graph import create_rag_graph
from rag.pipeline import RAGPipeline
from admin.upload_handler import upload_file
from admin.analytics import get_usage_stats, log_query
from utils.file_utils import save_uploaded_file

app = FastAPI(title="Multi-Role RAG Chatbot", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline
rag_pipeline = RAGPipeline()
rag_graph = create_rag_graph(rag_pipeline)

@app.post("/chat")
async def chat(
    message: str = Form(...),
    token: str = Form(...)
):
    """Chat endpoint for all user roles"""
    try:
        user = verify_token(token)
        user_role = user.get("role")
        
        # Log the query
        await log_query(user["username"], user_role, message, datetime.now())
        
        # Process through RAG graph
        result = rag_graph.invoke({
            "query": message,
            "role": user_role
        })
        
        return {"response": result["answer"], "context": result.get("context", [])}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/admin/upload")
async def admin_upload(
    file: UploadFile = File(...),
    category: str = Form(...),
    token: str = Form(...)
):
    """Admin file upload endpoint"""
    try:
        user = verify_token(token)
        if user.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")
        
        file_path = await save_uploaded_file(file)
        await upload_file(file_path, category)
        
        return {"message": "File uploaded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/admin/stats")
async def get_stats(token: str = Form(...)):
    """Admin statistics endpoint"""
    try:
        user = verify_token(token)
        if user.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")
        
        stats = await get_usage_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    """Login endpoint"""
    # Simple authentication (in production, use proper user management)
    if username in ["admin", "teacher", "student"]:
        token = create_access_token(data={"username": username, "role": username})
        return {"access_token": token, "token_type": "bearer", "role": username}
    raise HTTPException(status_code=401, detail="Invalid credentials")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)