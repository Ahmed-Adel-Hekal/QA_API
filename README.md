# AI QA API

## 1. Architecture Overview
This project is an AI-powered Question Answering API where users can:
- **Register/Login** with JWT authentication.
- **Upload documents** (PDF, TXT, etc.).
- **Store document embeddings** in a per-user FAISS vector database.
- **Ask questions** and receive context-based answers using **Google Gemini API**.
- **Log all Q&A interactions** for analytics.

**Main Components**:
```
backend/
│── init.py # App factory, DB init, JWT config
│── models/ # SQLAlchemy models (User, AskLog)
│── routes/ # API routes (auth, upload, models)
│── vector_store.py # FAISS storage & search logic
vector_store/ # Per-user FAISS indexes & metadata
run.py # Entry point for running the app

```
---

## 2. Setup Instructions

### Prerequisites
- Python 3.10+
- Virtual environment (recommended)
- Google Gemini API key
- SQLite (default) or any SQLAlchemy-supported DB

---

### Installation
```bash
# Clone the repo
git clone <your_repo_url>
cd ai_qa_api

# Create & activate virtual env
python -m venv venv
source venv/bin/activate     # Mac/Linux
venv\Scripts\activate        # Windows

# Install dependencies
pip install -r requirements.txt
```
### Configuration
* Set Gemini API key

Open backend/routes/ask.py and backend/vector_store.py

Replace:
```
genai.configure(api_key="YOUR_HARDCODED_GEMINI_KEY")
with your actual key from Gemini API Console.
```

### Run the App
```
python run.py
```
-----------
3. Tech Stack
Backend Framework: Flask

Database: SQLite + SQLAlchemy

Auth: JWT (flask-jwt-extended)

Vector Store: FAISS

Embeddings & LLM: Google Gemini API

Logging: SQLAlchemy ORM model

## 4. API Usage

### Register
```http
POST /register
Content-Type: application/json
{
  "email": "test@example.com",
  "password": "123456"
}
```

### Login
```http
POST /login
Content-Type: application/json
{
  "email": "test@example.com",
  "password": "123456"
}
```
Returns:
```json
{
  "access_token": "<JWT_TOKEN>"
}
```

### Upload Document
```http
POST /upload
Authorization: Bearer <JWT_TOKEN>
Content-Type: multipart/form-data
file: <your_file.pdf>
```

### Ask a Question
```http
POST /ask
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json
{
  "question": "What is the main topic?"
}
```

### Get Logs
```http
GET /logs
Authorization: Bearer <JWT_TOKEN>
```

---

## 5. Known Limitations
- Free-tier Gemini API has **rate limits** (see: [Gemini Rate Limits](https://ai.google.dev/gemini-api/docs/rate-limits))
- No UI yet — API only.
- Only tested with small to medium documents.
- No role-based access (all authenticated users have the same permissions).
