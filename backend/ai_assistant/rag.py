import os
import hashlib
from pathlib import Path
from django.conf import settings
from sentence_transformers import SentenceTransformer
import chromadb

# Global variables for the model and client, initialized to None
_model = None
_client = None
_collection = None # Added for the collection

def _get_model():
    """Initializes and returns the SentenceTransformer model (lazy loading)."""
    global _model
    if _model is None:
        print("Initializing SentenceTransformer model...") # For debugging
        _model = SentenceTransformer(os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2'))
        print("SentenceTransformer model initialized.") # For debugging
    return _model

def _get_chroma_client():
    """Initializes and returns the ChromaDB client (lazy loading)."""
    global _client
    if _client is None:
        print("Initializing ChromaDB client...") # For debugging
        p = Path(os.getenv('CHROMA_DIR', str(settings.BASE_DIR.parent / 'vector_store')))
        if not p.is_absolute():
            p = (settings.BASE_DIR / p).resolve()
        p.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(p))
        print("ChromaDB client initialized.") # For debugging
    return _client

def _get_collection():
    """Gets or creates the ChromaDB collection (lazy loading)."""
    global _collection
    if _collection is None:
        client = _get_chroma_client()
        print("Getting or creating ChromaDB collection...") # For debugging
        _collection = client.get_or_create_collection('finance_documents')
        print("ChromaDB collection ready.") # For debugging
    return _collection

def _chunks(text, size=850, overlap=120):
    words = text.split()
    out = []
    start = 0
    while start < len(words):
        out.append(' '.join(words[start:start + size]))
        start += size - overlap
    return out

def index_document(doc):
    model = _get_model()
    col = _get_collection()
    chunks = _chunks(doc.extracted_text)
    ids = [f'u{doc.user_id}_d{doc.id}_c{i}' for i in range(len(chunks))]
    if chunks:
        print(f"Indexing {len(chunks)} chunks for document ID {doc.id}...") # For debugging
        col.upsert(
            ids=ids,
            documents=chunks,
            embeddings=model.encode(chunks).tolist(),
            metadatas=[{'user_id': doc.user_id, 'document_id': doc.id, 'name': doc.original_name} for _ in chunks]
        )
        print("Indexing complete.") # For debugging

def delete_document(doc):
    try:
        col = _get_collection() # Ensure collection is available
        col.delete(where={'$and': [{'document_id': doc.id}, {'user_id': doc.user_id}]})
        print(f"Deleted document chunks for user {doc.user_id}, doc {doc.id}") # For debugging
    except Exception as e:
        print(f"Error deleting document {doc.id}: {e}") # For debugging

def retrieve(user, query, n=5):
    try:
        model = _get_model() # Ensure model is available
        col = _get_collection() # Ensure collection is available
        print(f"Retrieving {n} results for query: '{query}' for user {user.id}...") # For debugging
        result = col.query(
            query_embeddings=[model.encode([query])[0].tolist()],
            n_results=n,
            where={'user_id': user.id}
        )
        docs = (result.get('documents') or [[]])[0]
        print(f"Retrieved {len(docs)} document chunks.") # For debugging
        return '\n\n'.join(docs)
    except Exception as e:
        print(f"Error retrieving documents for user {user.id}: {e}") # For debugging
        return ''
