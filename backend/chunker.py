from typing import List, Dict


class TextChunker:
    
    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to each chunk
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        text_length = len(text)
        chunk_id = 0
        
        while start < text_length:
            # Calculate end position
            end = start + self.chunk_size
            
            # If not the last chunk, try to break at sentence or word boundary
            if end < text_length:
                # Look for sentence ending
                sentence_end = self._find_sentence_boundary(text, end)
                if sentence_end > start:
                    end = sentence_end
                else:
                    # Fall back to word boundary
                    word_end = self._find_word_boundary(text, end)
                    if word_end > start:
                        end = word_end
            
            # Extract chunk
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunk_data = {
                    'chunk_id': chunk_id,
                    'text': chunk_text,
                    'start_pos': start,
                    'end_pos': end
                }
                
                # Add metadata if provided
                if metadata:
                    chunk_data.update(metadata)
                
                chunks.append(chunk_data)
                chunk_id += 1
            
            # Move start position (with overlap)
            start = end - self.overlap
            
            # Prevent infinite loop
            if start <= 0 and end >= text_length:
                break
        
        return chunks
    
    def chunk_document(self, doc_data: Dict) -> List[Dict]:
        """
        Chunk a document with page information.
        
        Args:
            doc_data: Document data from PDFProcessor
            
        Returns:
            List of chunks with document and page metadata
        """
        all_chunks = []
        
        for page_data in doc_data['pages']:
            page_metadata = {
                'filename': doc_data['filename'],
                'page_number': page_data['page_number'],
                'total_pages': doc_data['total_pages']
            }
            
            page_chunks = self.chunk_text(page_data['text'], page_metadata)
            all_chunks.extend(page_chunks)
        
        return all_chunks
    
    def _find_sentence_boundary(self, text: str, pos: int) -> int:
        """Find the nearest sentence ending after position."""
        sentence_endings = ['. ', '! ', '? ', '.\n', '!\n', '?\n']
        
        # Search forward for sentence ending (up to 100 chars)
        search_end = min(pos + 100, len(text))
        for i in range(pos, search_end):
            for ending in sentence_endings:
                if text[i:i+len(ending)] == ending:
                    return i + len(ending)
        
        return -1
    
    def _find_word_boundary(self, text: str, pos: int) -> int:
        """Find the nearest word boundary after position."""
        # Search forward for space (up to 50 chars)
        search_end = min(pos + 50, len(text))
        for i in range(pos, search_end):
            if text[i] == ' ':
                return i
        
        return pos
