from flask import Flask, jsonify, render_template, request
from dataclasses import asdict

from config import settings
from database import create_connection
import repository as repo

app = Flask(__name__, static_folder=settings.STATIC_DIR, template_folder=settings.TEMPLATES_DIR)
connection = create_connection(settings.DB_FILE)


def serialize_document(doc):
    """Convert Document object to JSON-serializable dict"""
    doc_dict = asdict(doc)
    # Convert pathlib.Path to string
    if 'file_path' in doc_dict and doc_dict['file_path']:
        doc_dict['file_path'] = str(doc_dict['file_path'])
    # Convert datetime objects to ISO format strings
    if 'created_at' in doc_dict and doc_dict['created_at']:
        doc_dict['created_at'] = doc_dict['created_at'].isoformat() if hasattr(doc_dict['created_at'], 'isoformat') else str(doc_dict['created_at'])
    if 'updated_at' in doc_dict and doc_dict['updated_at']:
        doc_dict['updated_at'] = doc_dict['updated_at'].isoformat() if hasattr(doc_dict['updated_at'], 'isoformat') else str(doc_dict['updated_at'])
    return doc_dict


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/documents")
def documents():
    content = request.args.get("content", "").strip()
    path = request.args.get("path", "").strip()

    if content:
        documents = repo.search_documents_by_content(connection, content)
    elif path:
        documents = repo.search_documents_by_path(connection, path)
    else:
        documents = repo.find_all_documents(connection)
    
    serialized_docs = [serialize_document(doc) for doc in documents]
    return jsonify(dict(data=serialized_docs))
    

if __name__ == "__main__":
    try:
        app.run(host="0.0.0.0", port=5000)
    finally:
        connection.close()
