# Enterprise Copilot

A RAG-based enterprise assistant application.

## Project Structure

```
enterprise-copilot/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── routes_ingest.py
│   │   │   └── routes_chat.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── logging.py
│   │   ├── rag/
│   │   │   ├── chunking.py
│   │   │   ├── embeddings.py
│   │   │   ├── vector_store.py
│   │   │   ├── retriever.py
│   │   │   ├── prompt.py
│   │   │   └── generator.py
│   │   ├── models/
│   │   │   └── schemas.py
│   │   └── data/
│   │       ├── raw/
│   │       └── index/
│   ├── requirements.txt
│   └── .env.example
└── README.md
```

## Getting Started

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`

3. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

4. Create a `.env` file from `.env.example`:
   ```bash
   cp backend/.env.example backend/.env
   ```
