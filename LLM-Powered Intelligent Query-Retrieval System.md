# LLM-Powered Intelligent Query-Retrieval System

## Overview

The LLM-Powered Intelligent Query-Retrieval System is a sophisticated document analysis and question-answering platform designed for real-world use cases in insurance, legal, HR, and compliance domains. The system processes large, unstructured documents and answers natural-language questions by making contextual decisions using advanced AI techniques.

## Key Features

- **Multi-format Document Support**: Processes PDF, DOCX, and email files
- **Semantic Search**: Uses vector embeddings for intelligent document retrieval
- **Contextual Reasoning**: Employs GPT-4 for sophisticated answer generation
- **Explainable AI**: Provides reasoning and source citations for all answers
- **RESTful API**: Clean, authenticated API endpoints for easy integration
- **Scalable Architecture**: Modular design for easy extension and maintenance

## System Architecture

The system consists of several interconnected components:

1. **Document Processing**: Handles file parsing, text extraction, and chunking
2. **Vector Store**: Manages embeddings and similarity search using OpenAI embeddings
3. **Query Processor**: Processes user queries and retrieves relevant information
4. **Answer Generator**: Uses GPT-4 to synthesize answers from retrieved context
5. **RESTful API**: FastAPI-based endpoints for system interaction

## Installation and Setup

### Prerequisites

- Python 3.11 or higher
- OpenAI API key
- Virtual environment (recommended)

### Installation Steps

1. Clone or download the project files
2. Navigate to the project directory:
   ```bash
   cd hackrx-query-system
   ```

3. Create and activate a virtual environment:
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install fastapi uvicorn python-multipart python-docx PyPDF2 openai python-dotenv psycopg2-binary pydantic
   ```

5. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

### Environment Configuration

Edit the `.env` file with your settings:

```env
# API Configuration
API_TOKEN=your-secure-api-token

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4

# Application Settings
DEBUG=True
LOG_LEVEL=INFO
MAX_CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

## Running the Application

Start the FastAPI server:

```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

### Authentication

All API endpoints require Bearer token authentication. Include the token in the Authorization header:

```
Authorization: Bearer your-api-token
```

### Endpoints

#### 1. Health Check
- **GET** `/health`
- **Description**: Check if the service is running
- **Authentication**: Not required

#### 2. System Statistics
- **GET** `/api/v1/stats`
- **Description**: Get system statistics and configuration
- **Authentication**: Required

#### 3. Upload Documents
- **POST** `/api/v1/upload`
- **Description**: Upload and process documents
- **Authentication**: Required
- **Body**: Multipart form data with files

#### 4. Process Query (Main Endpoint)
- **POST** `/api/v1/hackrx/run`
- **Description**: Process documents and answer questions
- **Authentication**: Required
- **Body**: JSON with documents and questions

#### 5. Clear System Data
- **DELETE** `/api/v1/clear`
- **Description**: Clear all processed documents and cache
- **Authentication**: Required

#### 6. Query Suggestions
- **GET** `/api/v1/suggestions`
- **Description**: Get query suggestions based on partial input
- **Authentication**: Required
- **Query Parameter**: `partial_query`

## Usage Examples

### Example 1: Basic Query Processing

```bash
curl -X POST "http://localhost:8000/api/v1/hackrx/run" \
  -H "Authorization: Bearer hackrx-demo-token" \
  -H "Content-Type: application/json" \
  -d '{
    "documents": ["path/to/your/document.pdf"],
    "questions": [
      "What is the coverage limit for medical expenses?",
      "What is the deductible amount?"
    ]
  }'
```

### Example 2: File Upload

```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "Authorization: Bearer hackrx-demo-token" \
  -F "files=@document1.pdf" \
  -F "files=@document2.docx"
```

### Example 3: System Statistics

```bash
curl -X GET "http://localhost:8000/api/v1/stats" \
  -H "Authorization: Bearer hackrx-demo-token"
```

## Sample Response

The system returns a detailed JSON response for each question, including the answer, confidence score, source references, and reasoning. A simplified example of the `answers` array, as expected by the platform, would look like this:

```json
{
  "answers": [
    {
      "question": "What is the coverage limit for medical expenses?",
      "answer": "Based on the insurance policy document, the coverage limit for medical expenses is $10,000 per year.",
      "confidence": 0.95,
      "sources": ["insurance_policy.pdf"],
      "reasoning": "The document explicitly states \'The policy covers medical expenses up to $10,000 per year\' in section 2.1 of the coverage details."
    }
  ]
}
```

For the submission platform, it expects a simplified `answers` array. The system provides a richer response with additional metadata (confidence, sources, reasoning) that can be used for evaluation or further analysis.

## Deployment Considerations for Submission

- **HTTPS Enabled**: While the application itself runs on HTTP, for production deployment and platform submission, it is expected that a reverse proxy or load balancer (e.g., Nginx, cloud load balancer) will handle HTTPS termination. Ensure your deployment environment provides HTTPS for the webhook URL.


## Testing

### Unit Tests

Run the test suite:

```bash
python -m pytest tests/
```

### Manual Testing

1. Start the server: `python main.py`
2. Test health endpoint: `curl http://localhost:8000/health`
3. Upload a test document using the upload endpoint
4. Query the system with sample questions

### Test Documents

Sample test documents are provided in the `test_documents/` directory for testing various file formats and use cases.

## Architecture Details

### Document Processing Pipeline

1. **File Ingestion**: Accepts files via upload or URL
2. **Text Extraction**: Extracts clean text from various formats
3. **Chunking**: Splits documents into overlapping chunks
4. **Vectorization**: Generates embeddings using OpenAI API
5. **Storage**: Stores embeddings in vector database

### Query Processing Pipeline

1. **Query Preprocessing**: Cleans and enhances user queries
2. **Similarity Search**: Finds relevant document chunks
3. **Clause Matching**: Advanced scoring and ranking
4. **Context Creation**: Assembles context for LLM
5. **Answer Generation**: Uses GPT-4 to generate answers

### Error Handling

The system includes comprehensive error handling:

- Input validation with detailed error messages
- Graceful handling of API failures
- Logging for debugging and monitoring
- Fallback responses for edge cases

## Performance Considerations

### Token Efficiency

- Optimized chunk sizes to minimize token usage
- Efficient prompt engineering for LLM calls
- Caching of query results to reduce API calls

### Latency Optimization

- Asynchronous processing where possible
- Efficient vector similarity search
- Connection pooling for database operations

### Scalability

- Modular architecture for easy scaling
- Stateless design for horizontal scaling
- Configurable parameters for different workloads

## Security

### Authentication

- Bearer token authentication for all endpoints
- Configurable token validation
- Secure token storage recommendations

### Data Protection

- Temporary file cleanup after processing
- No persistent storage of sensitive documents
- Secure API communication

## Deployment

### Docker Deployment

A Dockerfile is provided for containerized deployment:

```bash
docker build -t hackrx-query-system .
docker run -p 8000:8000 -e OPENAI_API_KEY=your-key hackrx-query-system
```

### Production Considerations

- Use environment variables for sensitive configuration
- Implement proper logging and monitoring
- Set up load balancing for high availability
- Configure HTTPS for secure communication

## Troubleshooting

### Common Issues

1. **OpenAI API Key Issues**
   - Ensure valid API key is set in environment
   - Check API quota and billing status

2. **Document Processing Errors**
   - Verify file format compatibility
   - Check file size limits
   - Ensure proper file encoding

3. **Memory Issues**
   - Adjust chunk size parameters
   - Monitor system memory usage
   - Consider document size limits

### Logging

The system provides detailed logging at different levels:
- INFO: General operation information
- ERROR: Error conditions and failures
- DEBUG: Detailed debugging information

## Contributing

### Code Style

- Follow PEP 8 Python style guidelines
- Use type hints for function parameters
- Include docstrings for all functions and classes

### Testing

- Write unit tests for new functionality
- Ensure all tests pass before submitting changes
- Include integration tests for API endpoints

## License

This project is developed for the HackRx 6.0 challenge.

## Support

For technical support or questions about the system, please refer to the documentation or contact the development team.

---

**Author**: Team Qbits
**Version**: 1.0.0  

