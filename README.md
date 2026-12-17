# Palm Mind RAG Backend

A document ingestion and conversational Retrieval-Augmented Generation (RAG) backend built with FastAPI. It allows users to upload PDF and TXT documents, process their content, generate embeddings, and ask questions based on the uploaded documents.

The application also supports multi-turn conversations and interview booking through an LLM.

## Features

### 1. Document Ingestion API
- Upload PDF and TXT documents.
- Extract text from uploaded documents.
- Support two chunking strategies:
  - Fixed-size chunking
  - Sentence-based chunking
- Generate text embeddings using Sentence Transformers.
- Store embeddings and document chunks in Weaviate Cloud.
- Store document metadata and chunk information in SQLite.

### 2. Conversational RAG API
- Answer questions using information from uploaded documents.
- Retrieve relevant document chunks through vector similarity search.
- Generate responses using Groq.
- Maintain conversation history using Redis.
- Support multi-turn conversations.

### 3. Interview Booking
- Identify interview booking requests using the LLM.
- Extract the candidate's name, email, interview date, and time.
- Ask users for missing booking information.
- Store confirmed bookings in SQLite.
- Prevent duplicate bookings within the same conversation session.

## Technologies Used

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Weaviate Cloud
- Redis Cloud
- Sentence Transformers
- Groq API
- PyMuPDF
- Pydantic

## Project Structure

```text
Palm Mind/
│
├── app/
│   ├── api/
│   │   ├── chat.py
│   │   └── documents.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── models.py
│   │
│   ├── schemas/
│   │   ├── booking.py
│   │   ├── chat.py
│   │   └── document.py
│   │
│   ├── services/
│   │   ├── booking_service.py
│   │   ├── chunking_service.py
│   │   ├── document_service.py
│   │   ├── embedding_service.py
│   │   ├── extraction_service.py
│   │   ├── llm_service.py
│   │   ├── memory_service.py
│   │   ├── rag_service.py
│   │   └── vector_service.py
│   │
│   └── main.py
│
├── tests/
│   ├── sample.txt
│   ├── test_chunking.py
│   ├── test_embedding.py
│   └── test_extraction.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.10 or later
- A Weaviate Cloud account
- A Redis Cloud account
- A Groq API key

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Aaron9115/palm-mind-backend.git
cd palm-mind-backend
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory using `.env.example` as a reference.

Configure the following variables:

```env
APP_NAME=Palm Mind RAG Backend
APP_ENV=development
DEBUG=True

DATABASE_URL=sqlite:///./palm_mind.db

WEAVIATE_URL=your-weaviate-cloud-url
WEAVIATE_API_KEY=your-weaviate-api-key

REDIS_URL=your-redis-cloud-url

LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace the placeholder values with your own credentials.

**Important:** Never upload your actual `.env` file or API keys to GitHub.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI provides interactive API documentation through Swagger UI.

Open:

```text
http://127.0.0.1:8000/docs
```

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Health check |
| POST | `/documents/upload` | Upload and process PDF/TXT documents |
| POST | `/chat/` | Ask questions and interact with the booking assistant |

### Document Upload

Send a multipart form request to:

```text
POST /documents/upload
```

Parameters:

- `file`: PDF or TXT document
- `chunking_strategy`: `fixed` or `sentence`

### Chat

Send a JSON request to:

```text
POST /chat/
```

Example:

```json
{
  "session_id": "session-001",
  "message": "What information is available in the uploaded document?"
}
```

The API returns a response containing the session ID and generated answer.

## Running Tests

Run the test suite using:

```bash
pytest -v
```

The tests cover:

- Fixed-size chunking
- Sentence-based chunking
- Invalid chunk size handling
- Embedding generation
- TXT text extraction

## Notes

- SQLite is used for document metadata, chunk information, and interview bookings.
- Weaviate Cloud is used for vector storage and similarity search.
- Redis Cloud is used for conversational memory.
- Groq is the configured LLM provider.
- The RAG workflow is implemented manually without using RetrievalQAChain.
- The application provides backend APIs only; Swagger UI is used for API documentation and testing.

