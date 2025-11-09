# app/main.py
import tempfile
import os
from fastapi import FastAPI, File, UploadFile, Form
from .agents import process_voice, process_email, search_insights, initialize_database
from .freshness import poll_gmail

app = FastAPI()

@app.on_event("startup")
async def startup():
    initialize_database()
    print("Backend ready at http://127.0.0.1:8000")

@app.post("/ingest/voice")
async def ingest_voice(file: UploadFile = File(...)):
    # Use tempfile on Windows
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        contents = await file.read()
        tmp_file.write(contents)
        tmp_path = tmp_file.name

    try:
        contact = process_voice(tmp_path)
        os.unlink(tmp_path)  # delete temp file
        return contact
    except Exception as e:
        os.unlink(tmp_path)
        raise e

@app.post("/ingest/email")
async def ingest_email(body: str = Form(...)):
    contact = process_email(body)
    return contact

@app.get("/search")
async def search(q: str, top_k: int = 5):
    results = search_insights(q, top_k)
    return {"results": results}

@app.post("/freshness/trigger")
async def trigger_freshness():
    try:
        poll_gmail()
        return {"status": "Gmail polled successfully"}
    except Exception as e:
        return {"error": str(e)}, 500