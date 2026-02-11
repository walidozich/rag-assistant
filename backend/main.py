from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
from typing import List

from pdf_processor import PDFProcessor
from chunker import TextChunker
from embeddings import EmbeddingGenerator
from vector_store import VectorStore
from rag_engine import RAGEngine


# Initialize FastAPI app
app = FastAPI(title="RAG Chatbot API", version="1.0.0")

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize components
print("Initializing RAG components...")
embedding_generator = EmbeddingGenerator()
vector_store = VectorStore(embedding_dim=embedding_generator.embedding_dim)
pdf_processor = PDFProcessor()
chunker = TextChunker(chunk_size=500, overlap=50)
rag_engine = RAGEngine(vector_store, embedding_generator)
print("RAG components initialized!")

# Store uploaded documents info
uploaded_documents = []


# Request/Response models
class QuestionRequest(BaseModel):
    question: str


class AnswerResponse(BaseModel):
    answer: str
    sources: List[dict]


class DocumentInfo(BaseModel):
    filename: str
    total_pages: int
    chunks_count: int


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "message": "RAG Chatbot API is running",
        "status": "healthy",
        "stats": vector_store.get_stats()
    }


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload and process a PDF file.
    
    Args:
        file: PDF file to upload
        
    Returns:
        Document information and processing status
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    try:
        # Save uploaded file
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        print(f"Processing PDF: {file.filename}")
        
        # Extract text from PDF
        doc_data = pdf_processor.extract_text_from_pdf(file_path)
        
        # Chunk the document
        chunks = chunker.chunk_document(doc_data)
        
        if not chunks:
            raise HTTPException(status_code=400, detail="No text could be extracted from the PDF")
        
        print(f"Created {len(chunks)} chunks")
        
        # Generate embeddings
        chunk_texts = [chunk['text'] for chunk in chunks]
        embeddings = embedding_generator.generate_embeddings(chunk_texts)
        
        # Add to vector store
        vector_store.add_documents(embeddings, chunks)
        vector_store.save()
        
        # Store document info
        doc_info = {
            'filename': file.filename,
            'total_pages': doc_data['total_pages'],
            'chunks_count': len(chunks)
        }
        uploaded_documents.append(doc_info)
        
        return {
            "message": f"Successfully processed {file.filename}",
            "document": doc_info
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question and get an answer based on uploaded documents.
    
    Args:
        request: Question request
        
    Returns:
        Answer with sources
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    try:
        # Get answer from RAG engine
        result = rag_engine.answer_question(request.question, top_k=5)
        
        return AnswerResponse(
            answer=result['answer'],
            sources=result['sources']
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error answering question: {str(e)}")


@app.get("/documents", response_model=List[DocumentInfo])
async def get_documents():
    """Get list of uploaded documents."""
    return uploaded_documents


@app.delete("/documents")
async def clear_documents():
    """Clear all documents from the vector store."""
    vector_store.clear()
    vector_store.save()
    uploaded_documents.clear()
    
    # Clear uploads directory
    for filename in os.listdir(UPLOAD_DIR):
        file_path = os.path.join(UPLOAD_DIR, filename)
        if os.path.isfile(file_path):
            os.remove(file_path)
    
    return {"message": "All documents cleared"}


@app.get("/stats")
async def get_stats():
    """Get vector store statistics."""
    return vector_store.get_stats()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
