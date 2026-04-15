# Smart Learning & Exam Prep Assistant (Local RAG)

A modular Flask + static HTML project for:
- Uploading study files (`.pdf`, `.txt`, `.md`)
- Retrieving context with local MiniLM embeddings (`all-MiniLM-L6-v2`)
- Answering user questions from indexed content
- Generating exam-style practice questions from retrieved context

No external AI API calls are used.

## Stack
- Backend: Flask (modular blueprint + services)
- Frontend: Static HTML/CSS/JS (dynamic, API-driven)
- Embeddings: `sentence-transformers/all-MiniLM-L6-v2` (local)
- Parsing: `pypdf` for PDFs
- Retrieval: local cosine similarity over persisted embeddings

## Project Structure

```text
app/
  __init__.py
  config.py
  routes/
    api.py
  services/
    container.py
    document_service.py
    embedding_service.py
    exam_service.py
    rag_service.py
    vector_store_service.py
  utils/
    file_utils.py
    text_utils.py
frontend/
  index.html
  assets/
    css/styles.css
    js/app.js
    fonts/
      README.txt
run.py
requirements.txt
```

## Run Locally

1. Create environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Start the app:

```bash
python run.py
```

3. Open:

```text
http://127.0.0.1:5000
```

## Font Requirement (Poppins Bold)

The frontend is configured to use local `Poppins` bold via `@font-face`.

To guarantee rendering, place `Poppins-Bold.ttf` at:

```text
frontend/assets/fonts/Poppins-Bold.ttf
```

No external font CDN is used.

## Notes
- First model load may take time when embedding model is initialized.
- Indexed vectors are saved in `data/vector_store/` for local persistence.
- Uploaded files are stored in `data/uploads/`.
