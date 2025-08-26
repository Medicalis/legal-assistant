import os, uuid
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
import pdfplumber
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from datetime import datetime

load_dotenv()

QDRANT_HOST = os.getenv('QDRANT_HOST', 'localhost')
QDRANT_PORT = int(os.getenv('QDRANT_PORT', '6333'))
COLLECTION_NAME = os.getenv('COLLECTION_NAME', 'legal_docs')
EMBED_MODEL = os.getenv('EMBED_MODEL', 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
embedder = SentenceTransformer(EMBED_MODEL)

def read_pdf_bytes(b: bytes) -> str:
    text = []
    with open('tmp.pdf','wb') as f:
        f.write(b)
    try:
        with pdfplumber.open('tmp.pdf') as pdf:
            for p in pdf.pages:
                text.append(p.extract_text() or '')
    finally:
        try:
            os.remove('tmp.pdf')
        except:
            pass
    return '\n'.join(text)

def chunk_text(text, chunk_size=800, overlap=120):
    text = text.replace('\r','').strip()
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return [c for c in chunks if c.strip()]

def ensure_collection(dim):
    try:
        col = client.get_collections()
        names = [c.name for c in col.collections]
    except Exception:
        names = []
    if COLLECTION_NAME not in names:
        client.recreate_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=dim, distance=Distance.COSINE)
        )

def index_bytes(b: bytes, filename: str):
    # naive: assume PDF or TXT bytes
    text = ''
    if filename.lower().endswith('.pdf'):
        text = read_pdf_bytes(b)
    else:
        try:
            text = b.decode('utf-8', errors='ignore')
        except:
            text = ''
    chunks = chunk_text(text)
    if not chunks:
        return 0
    emb = embedder.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
    dim = emb.shape[1]
    ensure_collection(dim)
    points = []
    now = datetime.utcnow().isoformat() + 'Z'
    for c, v in zip(chunks, emb):
        points.append(PointStruct(id=str(uuid.uuid4()), vector=v.tolist(), payload={ 'content': c, 'meta': {'source': filename, 'ingested_at': now}}))
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    return len(points)

if __name__ == '__main__':
    # simple run: index files in data/docs/
    folder = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'docs')
    folder = os.path.abspath(folder)
    count = 0
    for fn in os.listdir(folder):
        path = os.path.join(folder, fn)
        with open(path, 'rb') as f:
            b = f.read()
            n = index_bytes(b, fn)
            print(f'Indexed {n} chunks from {fn}')
            count += n
    print('Total chunks:', count)
