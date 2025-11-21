import PyPDF2
from typing import List
import docx
import os

class DocumentParser:
    def __init__(self):
        pass
    
    def parse_pdf(self, file_path: str) -> str:
        """Parse PDF file and extract text"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    
    def parse_txt(self, file_path: str) -> str:
        """Parse TXT file and extract text"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    def parse_docx(self, file_path: str) -> str:
        """Parse DOCX file and extract text"""
        doc = docx.Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    def parse_file(self, file_path: str) -> str:
        """Parse file based on extension"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            return self.parse_pdf(file_path)
        elif ext == '.txt':
            return self.parse_txt(file_path)
        elif ext == '.docx':
            return self.parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

class TextChunker:
    def __init__(self, chunk_size: int = 512, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str) -> List[str]:
        """Chunk text into smaller pieces"""
        sentences = text.split('.')
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            if len(current_chunk) + len(sentence) < self.chunk_size:
                current_chunk += sentence + ". "
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                # Start new chunk with overlap
                current_chunk = sentence[-self.overlap:] + ". " + sentence + ". "
        
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks