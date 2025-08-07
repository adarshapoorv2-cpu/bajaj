"""
File handling module for document uploads and URL processing
"""

import os
import tempfile
import logging
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse
from urllib.request import urlretrieve, Request, urlopen
from urllib.error import URLError
from fastapi import UploadFile
import mimetypes

logger = logging.getLogger(__name__)

class FileHandler:
    """Handles file uploads and URL-based document retrieval"""
    
    def __init__(self, upload_dir: Optional[str] = None):
        self.upload_dir = upload_dir or tempfile.mkdtemp()
        self.supported_types = {
            'application/pdf': '.pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
            'application/msword': '.doc',
            'text/plain': '.txt',
            'message/rfc822': '.eml'
        }
        
        # Ensure upload directory exists
        os.makedirs(self.upload_dir, exist_ok=True)
    
    def handle_uploaded_files(self, files: List[UploadFile]) -> List[str]:
        """
        Handle uploaded files and return local file paths
        
        Args:
            files: List of uploaded files from FastAPI
            
        Returns:
            List of local file paths
        """
        file_paths = []
        
        for file in files:
            try:
                # Validate file type
                if not self._is_supported_file(file):
                    logger.warning(f"Unsupported file type: {file.content_type}")
                    continue
                
                # Generate unique filename
                filename = self._generate_filename(file.filename, file.content_type)
                file_path = os.path.join(self.upload_dir, filename)
                
                # Save the file
                with open(file_path, "wb") as buffer:
                    content = file.file.read()
                    buffer.write(content)
                
                file_paths.append(file_path)
                logger.info(f"Successfully saved uploaded file: {filename}")
                
            except Exception as e:
                logger.error(f"Error handling uploaded file {file.filename}: {str(e)}")
                continue
        
        return file_paths
    
    def handle_document_urls(self, urls: List[str]) -> List[str]:
        """
        Download documents from URLs and return local file paths
        
        Args:
            urls: List of document URLs
            
        Returns:
            List of local file paths
        """
        file_paths = []
        
        for url in urls:
            try:
                file_path = self._download_from_url(url)
                if file_path:
                    file_paths.append(file_path)
                    logger.info(f"Successfully downloaded document from: {url}")
                
            except Exception as e:
                logger.error(f"Error downloading document from {url}: {str(e)}")
                continue
        
        return file_paths
    
    def _is_supported_file(self, file: UploadFile) -> bool:
        """Check if the uploaded file type is supported"""
        content_type = file.content_type
        filename = file.filename or ""
        
        # Check by content type
        if content_type in self.supported_types:
            return True
        
        # Check by file extension
        _, ext = os.path.splitext(filename.lower())
        supported_extensions = ['.pdf', '.docx', '.doc', '.txt', '.eml', '.msg']
        
        return ext in supported_extensions
    
    def _generate_filename(self, original_filename: Optional[str], content_type: str) -> str:
        """Generate a unique filename for uploaded file"""
        import uuid
        
        # Get file extension
        if original_filename:
            _, ext = os.path.splitext(original_filename)
        else:
            ext = self.supported_types.get(content_type, '.txt')
        
        # Generate unique filename
        unique_id = str(uuid.uuid4())[:8]
        return f"upload_{unique_id}{ext}"
    
    def _download_from_url(self, url: str) -> Optional[str]:
        """
        Download a document from URL
        
        Args:
            url: URL to download from
            
        Returns:
            Local file path or None if failed
        """
        try:
            # Parse URL
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                raise ValueError(f"Invalid URL: {url}")
            
            # Create request with headers
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            request = Request(url, headers=headers)
            
            # Download file
            with urlopen(request, timeout=30) as response:
                content_type = response.headers.get('content-type', '').split(';')[0]
                
                # Generate filename
                filename = self._generate_filename_from_url(url, content_type)
                file_path = os.path.join(self.upload_dir, filename)
                
                # Save content
                with open(file_path, 'wb') as f:
                    f.write(response.read())
                
                return file_path
                
        except URLError as e:
            logger.error(f"URL error downloading {url}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error downloading {url}: {str(e)}")
            return None
    
    def _generate_filename_from_url(self, url: str, content_type: str) -> str:
        """Generate filename from URL and content type"""
        import uuid
        
        # Try to get filename from URL
        parsed = urlparse(url)
        url_filename = os.path.basename(parsed.path)
        
        if url_filename and '.' in url_filename:
            # Use URL filename with unique prefix
            unique_id = str(uuid.uuid4())[:8]
            name, ext = os.path.splitext(url_filename)
            return f"{unique_id}_{name}{ext}"
        else:
            # Generate filename based on content type
            unique_id = str(uuid.uuid4())[:8]
            ext = self._get_extension_from_content_type(content_type)
            return f"download_{unique_id}{ext}"
    
    def _get_extension_from_content_type(self, content_type: str) -> str:
        """Get file extension from content type"""
        if content_type in self.supported_types:
            return self.supported_types[content_type]
        
        # Try to guess from mimetypes
        ext = mimetypes.guess_extension(content_type)
        if ext:
            return ext
        
        return '.txt'  # Default extension
    
    def cleanup_temp_files(self, file_paths: List[str]):
        """Clean up temporary files"""
        for file_path in file_paths:
            try:
                if os.path.exists(file_path) and file_path.startswith(self.upload_dir):
                    os.remove(file_path)
                    logger.debug(f"Cleaned up temporary file: {file_path}")
            except Exception as e:
                logger.warning(f"Failed to clean up file {file_path}: {str(e)}")
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get information about a file"""
        try:
            stat = os.stat(file_path)
            _, ext = os.path.splitext(file_path)
            
            return {
                'path': file_path,
                'filename': os.path.basename(file_path),
                'extension': ext.lstrip('.'),
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'mime_type': mimetypes.guess_type(file_path)[0]
            }
        except Exception as e:
            logger.error(f"Error getting file info for {file_path}: {str(e)}")
            return {}

