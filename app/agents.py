# app/agents.py
import os
import uuid
import json
from typing import Dict, Any, List
from dotenv import load_dotenv
from openai import OpenAI





# Correct import for langchain-google-vertexai 1.0.10
from langchain_google_vertexai import ChatVertexAI
from langchain_google_vertexai import VertexAIEmbeddings
from vertexai.language_models import TextEmbeddingModel

from langchain_core.messages import HumanMessage
from google.cloud import aiplatform
from google.cloud import bigquery
from .db import Contact, upsert_contact, init_db, index

load_dotenv()
init_db()  # Initialize DB on import (safe now)

PROJECT_ID = os.getenv("GOOGLE_PROJECT_ID")
DATASET_ID = "crm_dataset"
TABLE_ID = "contacts"
ENDPOINT_NAME = "crm_vector_endpoint"
INDEX_NAME = "crm_vector_index"

# Global endpoint
_ENDPOINT = None

# MODELS – USE RETIRED-FIXED MODEL OR FALLBACK
gemini = ChatVertexAI(
    model_name="gemini-2.0-flash",  # Stable replacement for retired gemini-1.5-pro
    temperature=0.0
)
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
bq = bigquery.Client(project=os.getenv("GOOGLE_PROJECT_ID"))

def initialize_database():
    print("Database initialized.")

# 1. TRANSCRIBE
def transcribe_audio(audio_path: str) -> str:
    try:
        with open(audio_path, "rb") as f:
            transcript = openai_client.audio.transcriptions.create(
                model="whisper-1", file=f, response_format="text"
            )
        return transcript.strip()
    except Exception as e:
        print(f"[ERROR] Whisper: {e}")
        return "Transcription failed."

# 2. EXTRACT
def extract_crm_fields(text: str) -> Dict[str, Any]:
    prompt = f"""
    Extract CRM fields. Return ONLY valid JSON:
    {{
      "name": str or null,
      "company": str or null,
      "email": str or null,
      "deal_value": float or null,
      "next_step": str or null,
      "notes": str or null
    }}
    Text: {text}
    """
    try:
        resp = gemini.invoke([HumanMessage(content=prompt)])
        raw = resp.content.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception as e:
        print(f"[ERROR] Extract: {e}")
        return {"notes": text[:500]}  # Fallback

# 3. EMBED – FIXED WITH text-embedding-004
vertex_embedder = VertexAIEmbeddings(model_name="text-embedding-005")

def embed_text(text: str) -> List[float]:
    try:
        embedding = vertex_embedder.embed_query(text)
        print(f"[DEBUG] VertexAI embedding length: {len(embedding)}")
        return embedding
    except Exception as e:
        print(f"[ERROR] VertexAI embedding failed: {e}")
        return [0.0] * 768

# 4. PROCESS VOICE
def process_voice(file_path: str) -> Contact:
    transcript = transcribe_audio(file_path)
    fields = extract_crm_fields(transcript)
    embedding = embed_text(transcript)
    contact = Contact(
        id=str(uuid.uuid4()),
        name=fields.get("name"),
        company=fields.get("company"),
        email=fields.get("email"),
        deal_value=fields.get("deal_value"),
        next_step=fields.get("next_step"),
        notes=fields.get("notes") or transcript[:500],
        embedding=embedding,
    )
    upsert_contact(contact)
    return contact

# 5. PROCESS EMAIL
def process_email(email_body: str) -> Contact:
    fields = extract_crm_fields(email_body)
    embedding = embed_text(email_body)
    contact = Contact(
        id=str(uuid.uuid4()),
        **fields,
        embedding=embedding,
    )
    upsert_contact(contact)
    return contact

# 6. SEARCH
def search_insights(query: str, top_k: int = 5) -> List[Dict]:
    print(f"[DEBUG] SEARCH: {query}")

    try:
        # 1️⃣ Semantic search (Pinecone)
        query_embedding = embed_text(query)
        results = index.query(vector=query_embedding, top_k=top_k, include_metadata=True)
        if results and results.matches:
            return [
                {"id": match.id, **match.metadata}
                for match in results.matches
            ]
    except Exception as e:
        print(f"[WARN] Pinecone search failed: {e}")

    # 2️⃣ Fallback: BigQuery keyword search
    try:
        table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
        query_job = bq.query(f"SELECT * FROM `{table_ref}`")
        contacts = [dict(row) for row in query_job.result()]
        query_lower = query.lower()
        matches = [
            c for c in contacts
            if query_lower in " ".join([
                str(c.get("name", "")),
                str(c.get("company", "")),
                str(c.get("notes", "")),
                str(c.get("deal_value", ""))
            ]).lower()
        ]
        return matches[:top_k]
    except Exception as e:
        print(f"[ERROR] BigQuery fallback failed: {e}")
        return []

