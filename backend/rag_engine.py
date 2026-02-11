import google.generativeai as genai
from typing import List, Dict
import os
from dotenv import load_dotenv

load_dotenv()


class RAGEngine:
    
    def __init__(self, vector_store, embedding_generator):
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        print("RAG Engine initialized with Gemini API (gemini-2.5-flash)")
    
    def answer_question(self, question: str, top_k: int = 5) -> Dict:
        """
        Answer a question using RAG.
        
        Args:
            question: User's question
            top_k: Number of chunks to retrieve
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
        # Step 1: Generate embedding for the question
        question_embedding = self.embedding_generator.generate_embedding(question)
        
        # Step 2: Retrieve relevant chunks
        retrieved_chunks = self.vector_store.search(question_embedding, k=top_k)
        
        if not retrieved_chunks:
            return {
                'answer': "I don't have any documents to answer this question. Please upload some PDFs first.",
                'sources': [],
                'retrieved_chunks': []
            }
        
        # Step 3: Format context from retrieved chunks
        context = self._format_context(retrieved_chunks)
        
        # Step 4: Generate answer using Gemini
        answer = self._generate_answer(question, context)
        
        # Step 5: Format sources
        sources = self._format_sources(retrieved_chunks)
        
        return {
            'answer': answer,
            'sources': sources,
            'retrieved_chunks': retrieved_chunks
        }
    
    def _format_context(self, chunks: List[Dict]) -> str:
        """Format retrieved chunks into context for the LLM."""
        context_parts = []
        
        for i, chunk in enumerate(chunks, 1):
            filename = chunk.get('filename', 'Unknown')
            page = chunk.get('page_number', '?')
            text = chunk.get('text', '')
            
            context_parts.append(
                f"[Source {i}: {filename}, Page {page}]\n{text}\n"
            )
        
        return "\n".join(context_parts)
    
    def _generate_answer(self, question: str, context: str) -> str:
        """Generate answer using Gemini API."""
        prompt = f"""You are a helpful assistant that answers questions based on the provided document excerpts.

Context from documents:
{context}

Question: {question}

Instructions:
- Answer the question based ONLY on the information in the context above
- If the context doesn't contain enough information to answer the question, say so
- Be concise and accurate
- Cite which source(s) you used in your answer (e.g., "According to Source 1...")

Answer:"""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating answer: {str(e)}"
    
    def _format_sources(self, chunks: List[Dict]) -> List[Dict]:
        """Format source citations."""
        sources = []
        seen = set()
        
        for chunk in chunks:
            filename = chunk.get('filename', 'Unknown')
            page = chunk.get('page_number', '?')
            key = f"{filename}_{page}"
            
            if key not in seen:
                sources.append({
                    'filename': filename,
                    'page': page,
                    'text_preview': chunk.get('text', '')[:200] + '...'
                })
                seen.add(key)
        
        return sources
