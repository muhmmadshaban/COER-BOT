# Multi-Role RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot with role-based access control, FAISS vector store, conversation flow management, and a lightweight language model for fast inference.

## Features
- Role-based document access (Students, Teachers, Admins)
- FAISS vector database for efficient similarity search
- LangGraph for conversation flow management
- Small Language Model (SLM) for fast inference
- Admin panel for document management
- Query logging and analytics
- Hallucination detection

## Architecture
Backend (FastAPI) → RAG Pipeline → Vector Store (FAISS) → SLM  
Frontend (HTML/JS) ← Chat Interface

## Quickstart

1. Install dependencies:
    ```
    pip install -r requirements.txt
    ```

2. Configure environment:
    ```
    cp .env.example .env
    # Edit .env with your configuration
    ```

3. Run the application:
    ```
    cd backend
    python app.py
    ```

4. Access the app:
    - Chat interface: `http://localhost:8000`
    - Admin panel: `http://localhost:8000/admin`

## Roles
- Student: Access student and common documents  
- Teacher: Access teacher and common documents  
- Admin: Access all documents and manage the system

## API Endpoints
- `POST /chat` — Chat with the assistant  
- `POST /admin/upload` — Upload documents (admin only)  
- `GET /admin/stats` — Get usage statistics (admin only)  
- `POST /login` — User authentication

## File Structure
```
rag_chatbot/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── auth/
│   │   ├── jwt.py
│   │   └── roles.py
│   ├── rag/
│   │   ├── embed.py
│   │   ├── vectorstore.py
│   │   ├── documents.py
│   │   ├── pipeline.py
│   │   └── graph.py
│   ├── models/
│   │   └── slm.py
│   ├── database/
│   │   ├── rag_chatbot.db
│   │   └── query_logs.db
│   ├── admin/
│   │   ├── upload_handler.py
│   │   └── analytics.py
│   ├── utils/
│   │   ├── file_utils.py
│   │   └── text_clean.py
│   └── requirements.txt
├── frontend/
│   ├── dashboard/
│   │   ├── upload_page.html
│   │   ├── reports_page.html
│   │   └── logs_page.html
│   └── chatbot/
│       ├── index.html
│       └── chat.js
└── README.md
```

## Technologies
- Backend: FastAPI, Python  
- Vector Store: FAISS  
- Embeddings: SentenceTransformers (all-MiniLM-L6-v2)  
- Small Language Model: Phi-3-mini-4k-instruct (or Llama-3.1-8B, Mistral-7B)  
- Workflow Engine: LangGraph  
- Auth: JWT  
- Database: SQLite  
- Frontend: HTML5, JavaScript  
- File Parsing: PyPDF2, python-docx, built-in text handling

## Security & Compliance
- Role-Based Access Control enforced at API level  
- JWT token validation for protected endpoints  
- Input sanitization and file type validation  
- Rate limiting recommended for production  
- All user queries logged for audit trail

## Configuration & Customization
- Change SLM: update `SLM_MODEL_NAME` in `config.py`  
- Change embedding model: update `EMBEDDING_MODEL_NAME` in `config.py`  
- Enable GPU: install CUDA-enabled PyTorch and remove `load_in_8bit=True`  
- Add roles: extend `roles.py` and update `vectorstore.py`

## Troubleshooting
- "Invalid token": ensure login before chatting  
- "File type not allowed": supported: `.pdf`, `.txt`, `.docx`  
- "Admin access required": use admin credentials to upload  
- Slow responses: use quantized GGUF models with `llama.cpp` for CPU-only setups

## License
MIT License