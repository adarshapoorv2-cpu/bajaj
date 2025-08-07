"""
Document processing module for handling PDF, DOCX, and email files
"""

import os
import re
import email
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse
from urllib.request import urlretrieve
import tempfile

try:
    from docx import Document
except ImportError:
    Document = None

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Handles document parsing and text extraction"""
    
    def __init__(self, max_chunk_size: int = 1000, chunk_overlap: int = 200):
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap
    
    def process_documents(self, document_urls: List[str]) -> List[Dict[str, Any]]:
        """
        Process a list of document URLs/paths and extract text
        
        Args:
            document_urls: List of URLs or file paths to documents
            
        Returns:
            List of processed documents with metadata
        """
        processed_docs = []
        
        for doc_url in document_urls:
            try:
                # Download or access the document
                file_path = self._get_document_file(doc_url)
                
                # Extract text based on file type
                text_content = self._extract_text(file_path)
                
                # Clean and chunk the text
                chunks = self._chunk_text(text_content)
                
                # Create document metadata
                doc_info = {
                    'source': doc_url,
                    'file_path': file_path,
                    'file_type': self._get_file_type(file_path),
                    'text_content': text_content,
                    'chunks': chunks,
                    'chunk_count': len(chunks)
                }
                
                processed_docs.append(doc_info)
                logger.info(f"Successfully processed document: {doc_url}")
                
            except Exception as e:
                logger.error(f"Error processing document {doc_url}: {str(e)}")
                # Continue processing other documents
                continue
        
        return processed_docs
    
    def _get_document_file(self, doc_url: str) -> str:
        """
        Download document from URL or return local file path
        
        Args:
            doc_url: URL or file path to document
            
        Returns:
            Local file path to the document
        """
        # Check if it's a URL
        parsed = urlparse(doc_url)
        if parsed.scheme in ('http', 'https'):
            # Download the file
            temp_dir = tempfile.mkdtemp()
            filename = os.path.basename(parsed.path) or 'document'
            file_path = os.path.join(temp_dir, filename)
            
            try:
                urlretrieve(doc_url, file_path)
                return file_path
            except Exception as e:
                raise Exception(f"Failed to download document from {doc_url}: {str(e)}")
        else:
            # Assume it's a local file path
            if os.path.exists(doc_url):
                return doc_url
            else:
                raise Exception(f"Local file not found: {doc_url}")
    
    def _get_file_type(self, file_path: str) -> str:
        """Determine file type from extension"""
        _, ext = os.path.splitext(file_path.lower())
        return ext.lstrip('.')
    
    def _extract_text(self, file_path: str) -> str:
        """
        Extract text from document based on file type
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Extracted text content
        """
        file_type = self._get_file_type(file_path)
        
        if file_type == 'pdf':
            return self._extract_pdf_text(file_path)
        elif file_type in ['docx', 'doc']:
            return self._extract_docx_text(file_path)
        elif file_type in ['eml', 'msg']:
            return self._extract_email_text(file_path)
        elif file_type == 'txt':
            return self._extract_txt_text(file_path)
        else:
            # Try to read as plain text
            try:
                return self._extract_txt_text(file_path)
            except:
                raise Exception(f"Unsupported file type: {file_type}")
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file"""
        if PyPDF2 is None:
            raise Exception("PyPDF2 not installed. Cannot process PDF files.")
        
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
        
        return text.strip()
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        if Document is None:
            raise Exception("python-docx not installed. Cannot process DOCX files.")
        
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            raise Exception(f"Error extracting text from DOCX: {str(e)}")
        
        return text.strip()
    
    def _extract_email_text(self, file_path: str) -> str:
        """Extract text from email file"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                msg = email.message_from_file(file)
                
                text = ""
                # Extract subject
                if msg['Subject']:
                    text += f"Subject: {msg['Subject']}\n\n"
                
                # Extract body
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            text += part.get_payload(decode=True).decode('utf-8', errors='ignore')
                else:
                    text += msg.get_payload(decode=True).decode('utf-8', errors='ignore')
                
        except Exception as e:
            raise Exception(f"Error extracting text from email: {str(e)}")
        
        return text.strip()
    
    def _extract_txt_text(self, file_path: str) -> str:
        """Extract text from plain text file"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                return file.read().strip()
        except Exception as e:
            raise Exception(f"Error reading text file: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
        
        return text.strip()
    
    def _chunk_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Input text to chunk
            
        Returns:
            List of text chunks with metadata
        """
        # Clean the text first
        cleaned_text = self._clean_text(text)
        
        # Split into sentences for better chunking
        sentences = re.split(r'[.!?]+', cleaned_text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        chunks = []
        current_chunk = ""
        current_size = 0
        chunk_id = 0
        
        for sentence in sentences:
            sentence_size = len(sentence)
            
            # If adding this sentence would exceed chunk size, save current chunk
            if current_size + sentence_size > self.max_chunk_size and current_chunk:
                chunks.append({
                    'id': chunk_id,
                    'text': current_chunk.strip(),
                    'size': current_size,
                    'start_pos': len(''.join([c['text'] for c in chunks]))
                })
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = overlap_text + " " + sentence
                current_size = len(current_chunk)
                chunk_id += 1
            else:
                # Add sentence to current chunk
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                current_size = len(current_chunk)
        
        # Add the last chunk if it has content
        if current_chunk.strip():
            chunks.append({
                'id': chunk_id,
                'text': current_chunk.strip(),
                'size': current_size,
                'start_pos': len(''.join([c['text'] for c in chunks]))
            })
        
        return chunks
    
    def _get_overlap_text(self, text: str) -> str:
        """Get overlap text from the end of a chunk"""
        if len(text) <= self.chunk_overlap:
            return text
        
        # Try to find a good breaking point (sentence or word boundary)
        overlap_text = text[-self.chunk_overlap:]
        
        # Find the last sentence boundary
        last_sentence = overlap_text.rfind('.')
        if last_sentence > self.chunk_overlap // 2:
            return overlap_text[last_sentence + 1:].strip()
        
        # Find the last word boundary
        last_space = overlap_text.rfind(' ')
        if last_space > self.chunk_overlap // 2:
            return overlap_text[last_space + 1:].strip()
        
        return overlap_text

