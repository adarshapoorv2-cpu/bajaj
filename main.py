from fastapi import FastAPI, HTTPException, Depends, status, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
import logging
import tempfile
import asyncio
import datetime
import httpx  # For async HTTP requests

# Import our custom modules
from document_processor import DocumentProcessor
from file_handler import FileHandler
from vector_store import VectorStore
from query_processor import QueryProcessor
from enhanced_answer_generator import EnhancedAnswerGenerator

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="LLM-Powered Intelligent Query-Retrieval System",
    description="A system for processing documents and answering natural-language questions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global components
document_processor = DocumentProcessor(
    max_chunk_size=int(os.getenv("MAX_CHUNK_SIZE", 1000)),
    chunk_overlap=int(os.getenv("CHUNK_OVERLAP", 200))
)
file_handler = FileHandler()
vector_store = VectorStore()
query_processor = QueryProcessor(vector_store)
answer_generator = EnhancedAnswerGenerator(
    # Read model identifier from DEEPSEEK_MODEL environment variable.  It
    # defaults to the free DeepSeek R1 model when not specified.
    model_name=os.getenv("DEEPSEEK_MODEL", "deepseek/deepseek-r1-0528:free"),
    temperature=0.3
)

# Pydantic models for request/response
# Webhook models
class WebhookRegistration(BaseModel):
    url: str
    events: List[str]
    description: Optional[str] = None

class WebhookPayload(BaseModel):
    event_type: str
    data: Dict[str, Any]
    timestamp: Optional[str] = None

# Store registered webhooks
webhook_registry: List[Dict[str, Any]] = []

class QueryRequest(BaseModel):
    documents: List[str]  # URLs or file references
    questions: List[str]

class Answer(BaseModel):
    question: str
    answer: str
    confidence: float
    sources: List[str]
    reasoning: str

class QueryResponse(BaseModel):
    answers: List[Answer]

class UploadResponse(BaseModel):
    message: str
    uploaded_files: List[str]
    processed_chunks: int

class SystemStats(BaseModel):
    vector_store_stats: Dict[str, Any]
    cache_stats: Dict[str, Any]
    system_info: Dict[str, Any]

# Authentication dependency
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify Bearer token authentication"""
    token = credentials.credentials
    expected_token = os.getenv("API_TOKEN", "hackrx-demo-token")
    if token != expected_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "LLM-Powered Intelligent Query-Retrieval System", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Service is running"}

@app.get("/api/v1/stats", response_model=SystemStats)
async def get_system_stats(token: str = Depends(verify_token)):
    """Get system statistics"""
    return SystemStats(
        vector_store_stats=vector_store.get_stats(),
        cache_stats=query_processor.get_cache_stats(),
        system_info={
            "model_name": answer_generator.model_name,
            "chunk_size": document_processor.max_chunk_size,
            "chunk_overlap": document_processor.chunk_overlap
        }
    )

@app.post("/api/v1/upload", response_model=UploadResponse)
async def upload_documents(
    files: List[UploadFile] = File(...),
    token: str = Depends(verify_token)
):
    """Upload and process documents"""
    try:
        logger.info(f"Processing {len(files)} uploaded files")
        
        # Handle uploaded files
        file_paths = file_handler.handle_uploaded_files(files)
        
        if not file_paths:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No valid files were uploaded"
            )
        
        # Process documents
        processed_docs = document_processor.process_documents(file_paths)
        
        # Add to vector store
        chunks_added = vector_store.add_documents(processed_docs)
        
        return UploadResponse(
            message=f"Successfully processed {len(processed_docs)} documents",
            uploaded_files=[os.path.basename(fp) for fp in file_paths],
            processed_chunks=chunks_added
        )
        
    except Exception as e:
        logger.error(f"Error in upload endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing uploaded files: {str(e)}"
        )

@app.post("/api/v1/hackrx/run", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    token: str = Depends(verify_token)
):
    """
    Main endpoint for processing documents and answering questions
    """
    try:
        logger.info(f"Processing query with {len(request.documents)} documents and {len(request.questions)} questions")
        
        # Validate input
        if not request.questions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No questions provided"
            )
        
        # Process documents if provided
        if request.documents:
            # Handle document URLs/paths
            document_paths = file_handler.handle_document_urls(request.documents)
            
            if document_paths:
                # Process documents
                processed_docs = document_processor.process_documents(document_paths)
                
                # Add to vector store
                chunks_added = vector_store.add_documents(processed_docs)
                logger.info(f"Added {chunks_added} chunks from {len(processed_docs)} documents")
        
        # Check if we have any data in vector store
        stats = vector_store.get_stats()
        if stats['total_chunks'] == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No documents available for querying. Please upload documents first."
            )
        
        # Process queries
        query_results = query_processor.process_queries(request.questions, top_k=5)
        
        # Generate answers
        generated_answers = answer_generator.generate_answers(query_results)
        
        # Convert to response format
        answers = []
        for answer_data in generated_answers:
            answer = Answer(
                question=answer_data['question'],
                answer=answer_data['answer'],
                confidence=answer_data['confidence'],
                sources=answer_data['sources'],
                reasoning=answer_data['reasoning']
            )
            answers.append(answer)
        
        return QueryResponse(answers=answers)
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@app.delete("/api/v1/clear")
async def clear_system(token: str = Depends(verify_token)):
    """Clear all system data"""
    try:
        vector_store.clear()
        query_processor.clear_cache()
        return {"message": "System data cleared successfully"}
    except Exception as e:
        logger.error(f"Error clearing system: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error clearing system: {str(e)}"
        )

@app.get("/api/v1/suggestions")
async def get_query_suggestions(
    partial_query: str = "",
    token: str = Depends(verify_token)
):
    """Get query suggestions"""
    try:
        suggestions = query_processor.get_query_suggestions(partial_query)
        return {"suggestions": suggestions}
    except Exception as e:
        logger.error(f"Error getting suggestions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting suggestions: {str(e)}"
        )

# Webhook endpoints
@app.post("/api/v1/webhooks/register")
async def register_webhook(
    webhook: WebhookRegistration,
    token: str = Depends(verify_token)
):
    """Register a new webhook"""
    try:
        webhook_dict = webhook.dict()
        webhook_registry.append(webhook_dict)
        return {
            "message": "Webhook registered successfully",
            "webhook_id": len(webhook_registry) - 1
        }
    except Exception as e:
        logger.error(f"Error registering webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@app.get("/api/v1/webhooks")
async def list_webhooks(token: str = Depends(verify_token)):
    """List all registered webhooks"""
    return {"webhooks": webhook_registry}

@app.post("/api/v1/webhooks/{webhook_id}/test")
async def test_webhook(
    webhook_id: int,
    token: str = Depends(verify_token)
):
    """Send a test event to a registered webhook"""
    try:
        if webhook_id >= len(webhook_registry):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Webhook not found"
            )
        
        webhook = webhook_registry[webhook_id]
        test_payload = WebhookPayload(
            event_type="test_event",
            data={"message": "This is a test webhook event"},
            timestamp=datetime.datetime.now().isoformat()
        )
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                webhook["url"],
                json=test_payload.dict(),
                headers={"Content-Type": "application/json"}
            )
            
            return {
                "message": "Test webhook sent successfully",
                "status_code": response.status_code
            }
            
    except Exception as e:
        logger.error(f"Error testing webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@app.delete("/api/v1/webhooks/{webhook_id}")
async def delete_webhook(
    webhook_id: int,
    token: str = Depends(verify_token)
):
    """Delete a registered webhook"""
    try:
        if webhook_id >= len(webhook_registry):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Webhook not found"
            )
        
        webhook = webhook_registry.pop(webhook_id)
        return {
            "message": "Webhook deleted successfully",
            "deleted_webhook": webhook
        }
    except Exception as e:
        logger.error(f"Error deleting webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

