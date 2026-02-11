# RAG Chatbot - Document Question Answering System

A production-ready Retrieval-Augmented Generation (RAG) chatbot that answers questions based on PDF documents using semantic search and Google's Gemini API.

![RAG Architecture](https://img.shields.io/badge/RAG-Chatbot-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green) ![React](https://img.shields.io/badge/React-Frontend-61dafb)

## Features

- 📄 **PDF Processing**: Upload and process PDF documents with automatic text extraction
- 🔍 **Semantic Search**: FAISS-powered vector similarity search for accurate retrieval
- 🤖 **AI-Powered Answers**: Context-aware responses using Google Gemini API
- 📚 **Source Citations**: Every answer includes references to source documents and pages
- 💬 **Modern Chat UI**: Beautiful, responsive chat interface with glassmorphism design
- 🎯 **Drag & Drop**: Easy PDF upload with drag-and-drop support
- ⚡ **Real-time**: Instant question answering with typing indicators

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   React     │─────▶│   FastAPI    │─────▶│   Gemini    │
│  Frontend   │      │   Backend    │      │     API     │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │    FAISS     │
                     │ Vector Store │
                     └──────────────┘
```

### How RAG Works: Two AI Models

This chatbot uses **two separate AI models** for different purposes:

**1. HuggingFace BERT (Embeddings) 🔍**
- **Model:** `sentence-transformers/all-MiniLM-L6-v2`
- **Purpose:** Convert text into 384-dimensional vectors for similarity search
- **Runs:** Locally on your machine (free, no API calls)
- **Role:** The "librarian" that finds relevant document chunks

**2. Google Gemini (Answer Generation) 💬**
- **Model:** `gemini-2.5-flash`
- **Purpose:** Generate natural language answers from context
- **Runs:** Via API calls to Google's servers
- **Role:** The "reader" that understands and generates answers

**Complete Flow:**
```
PDF Upload → Extract Text → Split into Chunks
    ↓
HuggingFace BERT → Convert to Vectors → Store in FAISS
    ↓
User Question → BERT Embedding → Find Similar Chunks
    ↓
Top 5 Chunks + Question → Gemini API → Generate Answer
```

**Why Both?**
- **BERT** is perfect for fast, local similarity search (free)
- **Gemini** excels at understanding context and generating natural answers
- Together they create a powerful RAG system!

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PyPDF2**: PDF text extraction
- **sentence-transformers**: Text embeddings (all-MiniLM-L6-v2)
- **FAISS**: Vector similarity search
- **Google Gemini API**: Answer generation

### Frontend
- **React**: UI framework
- **Vite**: Build tool and dev server
- **Modern CSS**: Glassmorphism and gradient designs

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

5. **Start the backend server**:
   ```bash
   python main.py
   ```
   
   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies** (if not already done):
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   ```
   
   The app will be available at `http://localhost:5173`

## Usage

1. **Start both servers** (backend and frontend)
2. **Open your browser** to `http://localhost:5173`
3. **Upload a PDF** using the drag-and-drop area or file picker
4. **Ask questions** about the document in the chat interface
5. **View answers** with source citations showing document name and page numbers

## API Endpoints

### `POST /upload-pdf`
Upload and process a PDF document.

**Request**: Multipart form data with PDF file

**Response**:
```json
{
  "message": "Successfully processed document.pdf",
  "document": {
    "filename": "document.pdf",
    "total_pages": 10,
    "chunks_count": 45
  }
}
```

### `POST /ask`
Ask a question about uploaded documents.

**Request**:
```json
{
  "question": "What is the main topic?"
}
```

**Response**:
```json
{
  "answer": "The main topic is...",
  "sources": [
    {
      "filename": "document.pdf",
      "page": 1,
      "text_preview": "..."
    }
  ]
}
```

### `GET /documents`
List all uploaded documents.

### `DELETE /documents`
Clear all documents from the vector store.

## Project Structure

```
RAG challenge/
├── backend/
│   ├── main.py              # FastAPI app and routes
│   ├── pdf_processor.py     # PDF text extraction
│   ├── chunker.py          # Text chunking with overlap
│   ├── embeddings.py       # Embedding generation
│   ├── vector_store.py     # FAISS vector database
│   ├── rag_engine.py       # RAG logic with Gemini
│   ├── requirements.txt    # Python dependencies
│   ├── .env.example        # Environment template
│   └── uploads/            # Uploaded PDFs
│
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── ChatWidget.jsx
    │   │   ├── MessageList.jsx
    │   │   ├── MessageInput.jsx
    │   │   ├── PDFUpload.jsx
    │   │   └── DocumentList.jsx
    │   ├── services/
    │   │   └── api.js
    │   ├── App.jsx
    │   └── index.css
    └── package.json
```

## How It Works

1. **Document Upload**: PDFs are uploaded and text is extracted page by page
2. **Text Chunking**: Text is split into 500-character chunks with 50-character overlap
3. **Embedding Generation**: Each chunk is converted to a 384-dimensional vector
4. **Vector Storage**: Embeddings are stored in FAISS for fast similarity search
5. **Question Processing**: User questions are embedded using the same model
6. **Retrieval**: Top-5 most similar chunks are retrieved from FAISS
7. **Answer Generation**: Gemini API generates a contextual answer from retrieved chunks
8. **Citation**: Sources are returned with document name and page numbers

## Configuration

### Text Chunking
Modify in `backend/main.py`:
```python
chunker = TextChunker(chunk_size=500, overlap=50)
```

### Retrieval Count
Modify in `backend/rag_engine.py`:
```python
def answer_question(self, question: str, top_k: int = 5):
```

### Embedding Model
Modify in `backend/embeddings.py`:
```python
def __init__(self, model_name: str = 'sentence-transformers/all-MiniLM-L6-v2'):
```

