import os
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
import PyPDF2

from backend.vector_store import save_to_faiss

upload_bp = Blueprint('upload', __name__)

# Allowed file types
ALLOWED_EXTENSIONS = {'txt', 'pdf'}
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def chunk_text(text, chunk_size=500):
    """Split text into chunks of ~chunk_size words."""
    words = text.split()
    for i in range(0, len(words), chunk_size):
        yield " ".join(words[i:i+chunk_size])

@upload_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_file():
    # Check if file part exists
    if 'file' not in request.files:
        return jsonify({"msg": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"msg": "No selected file"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"msg": "File type not allowed"}), 400

    # Get user ID from JWT
    user_id = int(get_jwt_identity())

    # Save file in user-specific folder
    filename = secure_filename(file.filename)
    user_folder = os.path.join(UPLOAD_FOLDER, str(user_id))
    os.makedirs(user_folder, exist_ok=True)
    filepath = os.path.join(user_folder, filename)
    file.save(filepath)

    # Extract text
    text = ""
    if filename.lower().endswith(".txt"):
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
    elif filename.lower().endswith(".pdf"):
        with open(filepath, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                if page.extract_text():
                    text += page.extract_text()

    # Chunk text & save to FAISS
    chunks = list(chunk_text(text))
    save_to_faiss(user_id, chunks)

    return jsonify({
        "msg": "File uploaded & text stored in vector DB successfully",
        "user_id": user_id,
        "filename": filename,
        "chunks_stored": len(chunks),
        "text_preview": text[:200]  # just a preview
    }), 200
