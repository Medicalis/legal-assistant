from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List
import uvicorn
from . import rag, ingest

app = FastAPI(title='Legal Assistant API', version='0.1.0')

class AskIn(BaseModel):
    question: str
    top_k: int = 5

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.post('/ask')
def ask(body: AskIn):
    answer, sources = rag.answer_question(body.question, top_k=body.top_k)
    return {'answer': answer, 'sources': sources}

@app.post('/upload')
async def upload(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail='No file uploaded')
    content = await file.read()
    # index in memory/disk
    ingest.index_bytes(content, file.filename)
    return {'status': 'indexed', 'file': file.filename}

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)
