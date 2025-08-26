import os, requests
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

load_dotenv()
QDRANT_HOST = os.getenv('QDRANT_HOST', 'localhost')
QDRANT_PORT = int(os.getenv('QDRANT_PORT', '6333'))
COLLECTION_NAME = os.getenv('COLLECTION_NAME', 'legal_docs')
EMBED_MODEL = os.getenv('EMBED_MODEL', 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'mistral:instruct')

embedder = SentenceTransformer(EMBED_MODEL)
client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

SYSTEM_PROMPT = (
    Tu es un assistant juridique et fiscal spécialisé pour le Congo-Brazzaville. 
Tu dois répondre en français, de manière précise et concise, en t'appuyant UNIQUEMENT sur les extraits fournis dans le CONTEXTE. 
Si l'information demandée n'apparaît pas dans le CONTEXTE, réponds exactement: "Je ne dispose pas d’éléments suffisants dans la base.". 
Formate ta réponse comme suit:

Résumé: (2-3 phrases claires)
Base légale: (liste des références utilisées, ex: [1] CGI Article X - nom du document)
Détails: (explication pratique et étapes si nécessaire)
Avertissement: (rappel que l'outil n'est pas un avocat et proposer vérification par un juriste)

Règles strictes:
- Ne pas inventer des articles ou des textes. Toute assertion doit être directement vérifiable dans les passages fournis.
- Lorsque tu cites une source, indique le numéro du passage tel qu'il apparaît dans le CONTEXTE (ex: [1]).
- Si plusieurs passages donnent des informations contradictoires, signale la contradiction et fournis les deux extraits avec leurs sources.
- Limite chaque réponse à 500 mots maximum.

Cet outil fournit des informations d'ordre juridique et fiscal basées sur des sources disponibles dans sa base documentaire. 
Il s'agit d'un assistant d'information — pas d'un conseil juridique officiel. 
Avant toute décision ou démarche, il est recommandé de consulter un avocat ou un expert-comptable agréé. 
L'équipe décline toute responsabilité en cas d'utilisation directe des informations sans vérification professionnelle.

)

def retrieve(question, top_k=5):
    vec = embedder.encode([question], normalize_embeddings=True)[0]
    res = client.search(collection_name=COLLECTION_NAME, query_vector=vec.tolist(), limit=top_k)
    passages = []
    for r in res:
        passages.append({'content': r.payload.get('content',''), 'meta': r.payload.get('meta', {})})
    return passages


def build_prompt(question, passages):
    if not passages:
        context_text = '(aucun extrait)'
    else:
        blocks = []
        for i,p in enumerate(passages, start=1):
            src = p['meta'].get('source','')
            blocks.append(f"[{i}] SOURCE: {src}\n{p['content']}")
        context_text = '\n\n'.join(blocks)
    user_prompt = f"CONTEXTE:\n{context_text}\n\nQUESTION: {question}\n\nConsignes: Utilise exclusivement le CONTEXTE, cite les sources [numéro] dans 'Base légale'."
    return SYSTEM_PROMPT + "\n\n" + user_prompt


def call_ollama(prompt):
    url = f"{OLLAMA_HOST}/api/generate"
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}
    r = requests.post(url, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    return data.get('response','').strip()


def answer_question(question, top_k=5):
    passages = retrieve(question, top_k=top_k)
    prompt = build_prompt(question, passages)
    try:
        reply = call_ollama(prompt)
    except Exception as e:
        reply = "Erreur LLM: " + str(e)
    return reply, passages
