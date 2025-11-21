import os
from dotenv import load_dotenv

load_dotenv()

# JWT Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Database Configuration
DATABASE_URL = "sqlite:///./rag_chatbot.db"

# Vector Store Configuration
VECTOR_STORE_DIR = "vector_stores"
STUDENT_INDEX_PATH = f"{VECTOR_STORE_DIR}/faiss_student.index"
TEACHER_INDEX_PATH = f"{VECTOR_STORE_DIR}/faiss_teacher.index"
COMMON_INDEX_PATH = f"{VECTOR_STORE_DIR}/faiss_common.index"

# Model Configuration
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"  # Lightweight model
SLM_MODEL_NAME = "microsoft/Phi-3-mini-4k-instruct"  # Small LLM

# File Upload Configuration
UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'.pdf', '.txt', '.docx'}