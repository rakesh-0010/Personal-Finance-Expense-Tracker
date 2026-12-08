import os, hashlib
from pathlib import Path
from django.conf import settings
from sentence_transformers import SentenceTransformer
import chromadb
_model=None; _client=None

def _resources():
    global _model,_client
    if _model is None: _model=SentenceTransformer(os.getenv('EMBEDDING_MODEL','sentence-transformers/all-MiniLM-L6-v2'))
    if _client is None:
        p=Path(os.getenv('CHROMA_DIR',str(settings.BASE_DIR.parent/'vector_store')))
        if not p.is_absolute(): p=(settings.BASE_DIR/p).resolve()
        p.mkdir(parents=True,exist_ok=True); _client=chromadb.PersistentClient(path=str(p))
    return _model,_client.get_or_create_collection('finance_documents')
def _chunks(text,size=850,overlap=120):
    words=text.split(); out=[]; start=0
    while start<len(words):
        out.append(' '.join(words[start:start+size])); start+=size-overlap
    return out

def index_document(doc):
    model,col=_resources(); chunks=_chunks(doc.extracted_text)
    ids=[f'u{doc.user_id}_d{doc.id}_c{i}' for i in range(len(chunks))]
    if chunks: col.upsert(ids=ids,documents=chunks,embeddings=model.encode(chunks).tolist(),metadatas=[{'user_id':doc.user_id,'document_id':doc.id,'name':doc.original_name} for _ in chunks])

def delete_document(doc):
    try:
        _,col=_resources(); col.delete(where={'$and':[{'document_id':doc.id},{'user_id':doc.user_id}]})
    except Exception: pass

def retrieve(user,query,n=5):
    try:
        model,col=_resources(); result=col.query(query_embeddings=[model.encode([query])[0].tolist()],n_results=n,where={'user_id':user.id})
        docs=(result.get('documents') or [[]])[0]
        return '\n\n'.join(docs)
    except Exception: return ''
