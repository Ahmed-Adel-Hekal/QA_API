from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.vector_store import search_faiss
import google.generativeai as genai
import time
from backend.models.log import AskLog
from backend import db


ask_bp = Blueprint("ask", __name__)

genai.configure(api_key="YOUR_API_KEY_HERE") 

import time
from backend.models.log import AskLog
from backend import db

@ask_bp.route("/ask", methods=["POST"])
@jwt_required()
def ask_question():
    start_time = time.time()
    data = request.get_json()
    if not data or "question" not in data:
        return jsonify({"msg": "Please provide a 'question' in JSON body"}), 400

    question = data["question"]
    user_id = int(get_jwt_identity())

    chunks = search_faiss(user_id, question, top_k=3)
    if not chunks:
        return jsonify({"msg": "No documents found for this user"}), 404

    context = "\n\n".join(chunks)
    prompt = f"Answer the question based on the context below.\n\nContext:\n{context}\n\nQuestion: {question}\nAnswer:"

    model = genai.GenerativeModel("models/gemini-1.5-flash-latest")
    gemini_response = model.generate_content(prompt)
    answer = gemini_response.text

    # Measure time taken
    elapsed = round(time.time() - start_time, 2)

    # Save log
    log_entry = AskLog( 
        user_id=user_id,
        question=question,
        answer=answer,
        response_time=elapsed
    )
    db.session.add(log_entry)
    db.session.commit()

    return jsonify({
        "answer": answer,
        "response_time_seconds": elapsed
    })
