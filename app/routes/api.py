from flask import Blueprint, jsonify, request

from app.config import Config
from app.services.container import (
    get_document_service,
    get_embedding_service,
    get_exam_service,
    get_rag_service,
    get_vector_store_service,
)
from app.utils.file_utils import allowed_file, safe_filename

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok", "local_models": {"embedding": Config.EMBEDDING_MODEL_NAME}})


@api_bp.get("/stats")
def stats():
    vector_store_service = get_vector_store_service()
    return jsonify(vector_store_service.stats())


@api_bp.post("/upload")
def upload_documents():
    document_service = get_document_service()
    embedding_service = get_embedding_service()
    vector_store_service = get_vector_store_service()

    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "No files provided. Use form field name 'files'."}), 400

    uploaded = []
    all_chunks: list[str] = []
    all_metadata: list[dict] = []

    for file_storage in files:
        original_name = file_storage.filename or ""
        if not original_name:
            continue

        if not allowed_file(original_name, Config.ALLOWED_EXTENSIONS):
            return jsonify({"error": f"Unsupported file type in: {original_name}"}), 400

        clean_name = safe_filename(original_name)
        saved_path = document_service.save_upload(file_storage, clean_name)
        extracted_text = document_service.extract_text(saved_path)
        chunks = document_service.chunk_text(extracted_text)

        if not chunks:
            continue

        for idx, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_metadata.append(
                {
                    "file_name": clean_name,
                    "chunk_id": idx,
                    "text": chunk,
                    "source_path": str(saved_path),
                }
            )

        uploaded.append({"file": clean_name, "chunks": len(chunks)})

    if not all_chunks:
        return jsonify({"error": "No processable content found in uploaded files."}), 400

    embeddings = embedding_service.embed_texts(all_chunks)
    added = vector_store_service.add(embeddings, all_metadata)

    return jsonify(
        {
            "message": "Documents indexed successfully.",
            "uploaded": uploaded,
            "chunks_added": added,
            "stats": vector_store_service.stats(),
        }
    )


@api_bp.post("/ask")
def ask_question():
    rag_service = get_rag_service()

    payload = request.get_json(silent=True) or {}
    question = (payload.get("question") or "").strip()
    top_k = int(payload.get("top_k") or Config.DEFAULT_TOP_K)

    if not question:
        return jsonify({"error": "Question is required."}), 400

    answer = rag_service.answer_question(question, top_k=top_k)
    return jsonify(answer)


@api_bp.post("/generate-exam")
def generate_exam():
    exam_service = get_exam_service()

    payload = request.get_json(silent=True) or {}
    topic = (payload.get("topic") or "").strip()
    num_questions = int(payload.get("num_questions") or 5)
    num_questions = max(1, min(num_questions, 20))

    questions = exam_service.generate_questions(topic=topic, count=num_questions)
    if not questions:
        return jsonify({"error": "No indexed content available. Upload study material first."}), 400

    return jsonify({"topic": topic or "General Revision", "questions": questions})
