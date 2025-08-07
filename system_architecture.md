# LLM-Powered Intelligent Query-Retrieval System Architecture

## 1. Overview

The system will be an LLM-Powered Intelligent Query-Retrieval System designed to process large, unstructured documents and answer natural-language questions by making contextual decisions. It will support various document types, perform semantic search using vector embeddings, retrieve and match relevant clauses, reason over them, and return structured JSON responses with explanations.

## 2. Components and Technologies

### 2.1. Input Handling
- **Purpose:** Accept documents (PDF, DOCX, emails) as uploaded files or blob URLs and natural-language queries.
- **Technologies:** FastAPI for API endpoints, Python libraries for document parsing (e.g., `python-docx`, `PyPDF2`, `email` module).

### 2.2. Document Processing & Vectorization
- **Purpose:** Parse documents into clean text, chunk them, generate embeddings, and store them in a vector database.
- **Technologies:**
    - **Text Extraction:** Custom Python scripts using `python-docx`, `PyPDF2`, `email` module.
    - **Chunking:** Langchain or custom implementation for text splitting with overlap.
    - **Embedding Model:** OpenAI Embeddings API or Sentence-Transformers (e.g., `all-MiniLM-L6-v2`).
    - **Vector Database:** Pinecone (for cloud deployment) or FAISS (for local/on-premise).

### 2.3. Query Processing
- **Purpose:** Convert incoming queries into embeddings, retrieve relevant document chunks, and implement clause matching and scoring.
- **Technologies:**
    - **Embedding Model:** Same as document processing (for consistency).
    - **Vector Database:** Pinecone/FAISS for similarity search.
    - **Clause Matching:** Custom Python logic based on semantic similarity and scoring mechanism.

### 2.4. Contextual Reasoning & Answer Generation
- **Purpose:** Synthesize answers from retrieved context using an LLM and provide explainable decision rationale.
- **Technologies:**
    - **Large Language Model (LLM):** GPT-4 (via OpenAI API) or a similar powerful LLM.
    - **Reasoning:** Prompt engineering to guide the LLM in synthesizing answers and generating explanations/citations.

### 2.5. API Design
- **Purpose:** Expose a RESTful API for external interaction.
- **Technologies:** FastAPI for robust and high-performance API development.
    - **Base Path:** `/api/v1`
    - **Endpoint:** `POST /hackrx/run`
    - **Request Body:** JSON with `documents` (URL/file reference) and `questions` (array of questions).
    - **Response Body:** JSON with `answers` array, confidence scores, and source references.

### 2.6. Authentication & Error Handling
- **Purpose:** Secure the API and provide informative error responses.
- **Technologies:** FastAPI's security features for Bearer token authentication. Custom exception handlers for error codes.

### 2.7. Database (Metadata & User Management)
- **Purpose:** Store metadata about documents, users, and potentially API keys.
- **Technologies:** PostgreSQL.

### 2.8. Deployment & Containerization
- **Purpose:** Package the application for easy deployment and ensure scalability.
- **Technologies:** Docker for containerization, Docker Compose for multi-service orchestration (if PostgreSQL is run as a separate container).

## 3. Data Flow

1. **User Request:** User sends a POST request to `/api/v1/hackrx/run` with documents and questions.
2. **Input Handling:** FastAPI receives the request. Documents are downloaded/processed, and questions are extracted.
3. **Document Processing:** Documents are parsed, cleaned, chunked, and converted into embeddings.
4. **Vector Storage:** Embeddings are stored in Pinecone/FAISS.
5. **Query Processing:** User questions are converted into embeddings, and relevant document chunks are retrieved from the vector database.
6. **Clause Matching:** Retrieved chunks are refined using clause matching and scoring.
7. **LLM Reasoning:** The LLM (GPT-4) synthesizes answers and explanations from the matched clauses.
8. **JSON Output:** The system constructs a structured JSON response with answers, confidence scores, and source references.
9. **API Response:** FastAPI sends the JSON response back to the user.

## 4. Evaluation Criteria Considerations

- **Accuracy:** Focus on robust parsing, high-quality embeddings, and precise LLM prompting.
- **Token Efficiency:** Optimize chunk size, prompt length, and LLM calls.
- **Latency:** Utilize efficient vector search, asynchronous API calls, and optimized LLM interactions.
- **Reusability:** Modular code design, clear functions, and well-defined interfaces.
- **Explainability:** Ensure LLM output includes clear citations and reasoning steps.

## 5. Documentation & Delivery

- Clean, commented code.
- Comprehensive README with setup, usage, and sample `curl` commands.
- Sample JSON response.
- Unit and integration tests.
- Docker setup.
- Assumptions and future improvements documented.

