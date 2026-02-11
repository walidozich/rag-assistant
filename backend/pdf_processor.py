import PyPDF2
from typing import List, Dict
import os


class PDFProcessor:
    
    def extract_text_from_pdf(self, pdf_path: str) -> Dict[str, any]:
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        filename = os.path.basename(pdf_path)
        pages_data = []
        full_text = ""
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                for page_num in range(total_pages):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    
                    # Clean the text
                    text = self._clean_text(text)
                    
                    pages_data.append({
                        'page_number': page_num + 1,
                        'text': text
                    })
                    
                    full_text += f"\n[Page {page_num + 1}]\n{text}\n"
                
                return {
                    'filename': filename,
                    'total_pages': total_pages,
                    'pages': pages_data,
                    'full_text': full_text.strip()
                }
        
        except Exception as e:
            raise Exception(f"Error processing PDF {filename}: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove common PDF artifacts
        text = text.replace('\x00', '')
        
        return text.strip()
