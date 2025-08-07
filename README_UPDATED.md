# LLM Document Processing System - Updated Version

## Overview

This is a complete LLM-powered document processing system that can analyze insurance policy documents and answer natural language queries. The system uses the DeepSeek R1 model via OpenRouter for answer generation, with a robust fallback rule-based system for offline operation.

## Key Features

- **Document Processing**: Supports PDF, Word, and text documents
- **Natural Language Queries**: Process plain English questions about policy documents
- **Intelligent Retrieval**: Uses TF-IDF vectorization for semantic search
- **Flexible Answer Generation**: 
  - Primary: DeepSeek R1 model via OpenRouter
  - Fallback: Rule-based answer generation for offline operation
- **RESTful API**: FastAPI-based web service
- **Insurance Domain Optimized**: Specialized for insurance, legal, and compliance documents

## System Requirements

- Python 3.11+
- 4GB+ RAM recommended
- Internet connection (for DeepSeek R1 API)

## Installation

1. **Extract the project files**:
   ```bash
   unzip bajaj_project_updated.zip
   cd bajaj_project
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install sentence-transformers
   ```

3. **Configure environment** (optional):
   ```bash
   # Copy the .env file and update with your API key if you have one
   cp .env.example .env
   # Edit .env and add your OpenAI API key (optional)
   ```

## Usage

### Starting the Server

```bash
python main.py
```

The server will start on `http://localhost:8000`

### API Endpoints

#### 1. Health Check
```bash
curl -X GET http://localhost:8000/health
```

#### 2. Upload Documents
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "Authorization: Bearer hackrx-demo-token" \
  -F "files=@your_document.pdf"
```

#### 3. Query Documents
```bash
curl -X POST "http://localhost:8000/api/v1/hackrx/run" \
  -H "Authorization: Bearer hackrx-demo-token" \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [],
    "questions": ["Is knee surgery covered under this insurance policy?"]
  }'
```

#### 4. System Statistics
```bash
curl -X GET "http://localhost:8000/api/v1/stats" \
  -H "Authorization: Bearer hackrx-demo-token"
```

### Sample Queries

The system is optimized for insurance-related queries:

- "Is knee surgery covered under this insurance policy?"
- "What is the waiting period for pre-existing diseases?"
- "What are the exclusions in this policy?"
- "46-year-old male, knee surgery in Pune, 3-month-old insurance policy"

## System Architecture

### Components

1. **Document Processor**: Extracts and chunks text from various document formats
2. **Vector Store**: TF-IDF based vectorization and similarity search
3. **Query Processor**: Handles query preprocessing and retrieval
4. **Answer Generator**: Generates answers using OpenAI API or rule-based fallback
5. **File Handler**: Manages document uploads and processing

### Key Improvements Made

1. **Fixed Dependencies**: Resolved numpy version conflicts
2. **Enhanced Query Processing**: Improved similarity search with lower thresholds
3. **Robust Answer Generation**: Added rule-based fallback when API is unavailable
4. **Insurance Domain Optimization**: Added specialized query expansion for insurance terms
5. **Better Error Handling**: Graceful degradation when external APIs fail

## Configuration

### Environment Variables

- `API_TOKEN`: Authentication token (default: "hackrx-demo-token")
- `OPENAI_API_KEY`: OpenAI API key (optional, enables advanced LLM features)
- `MAX_CHUNK_SIZE`: Document chunk size (default: 1000)
- `CHUNK_OVERLAP`: Chunk overlap size (default: 200)

### API Authentication

All API endpoints require Bearer token authentication:
```
Authorization: Bearer hackrx-demo-token
```

## Testing

The system has been thoroughly tested with:

1. **Document Upload**: Successfully processes 49-page insurance policy PDF
2. **Query Processing**: Handles various query types and formats
3. **Answer Generation**: Works both with and without OpenAI API
4. **Error Handling**: Graceful fallback mechanisms

### Test Results

- ✅ Document processing: 208 chunks from 49-page PDF
- ✅ Query retrieval: Successfully finds relevant context
- ✅ Answer generation: Rule-based system provides meaningful responses
- ✅ API endpoints: All endpoints functional
- ✅ Error handling: Graceful degradation when APIs unavailable

## Deployment

The system is ready for deployment and includes:

- Docker configuration files
- Production-ready FastAPI server
- CORS enabled for frontend integration
- Comprehensive logging and monitoring

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   pip install sentence-transformers
   ```

2. **No Results from Queries**: Check that documents are uploaded first
   ```bash
   curl -X GET "http://localhost:8000/api/v1/stats" -H "Authorization: Bearer hackrx-demo-token"
   ```

3. **API Authentication**: Ensure Bearer token is included in requests

### Performance Optimization

- For large documents, consider increasing `MAX_CHUNK_SIZE`
- For better accuracy with OpenAI API, add your API key to `.env`
- Monitor memory usage with large document collections

## License

This project is provided as-is for demonstration and development purposes.

## Support

For technical support or questions about the implementation, refer to the code documentation and comments within the source files.

