# app/db.py
import os
from google.cloud import bigquery
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec  # ← Correct import for v7.3.0

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_PROJECT_ID")
DATASET_ID = "crm_dataset"
TABLE_ID = "contacts"

bq = bigquery.Client(project=PROJECT_ID)

# Pinecone — FIXED v7.3.0 SYNTAX
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
INDEX_NAME = "zero-click-crm"

# Create index if not exists (serverless)
if INDEX_NAME not in pc.list_indexes().names():
    pc.create_index(
        name=INDEX_NAME,
        dimension=768,
        metric="cosine",
        spec=ServerlessSpec(  # ← FIXED: Lowercase 's' in ServerlessSpec
            cloud="aws",
            region="us-east-1"
        )
    )
index = pc.Index(INDEX_NAME)

class Contact(BaseModel):
    id: str
    name: str | None = None
    company: str | None = None
    email: str | None = None
    deal_value: float | None = None
    next_step: str | None = None
    notes: str | None = None
    embedding: List[float] | None = None

def init_db():
    dataset = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset.location = "US"
    bq.create_dataset(dataset, exists_ok=True)
    table = bigquery.Table(f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}", schema=[
        bigquery.SchemaField("id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("name", "STRING"),
        bigquery.SchemaField("company", "STRING"),
        bigquery.SchemaField("email", "STRING"),
        bigquery.SchemaField("deal_value", "FLOAT"),
        bigquery.SchemaField("next_step", "STRING"),
        bigquery.SchemaField("notes", "STRING"),
    ])
    bq.create_table(table, exists_ok=True)
    print("Zero-Click CRM READY. Upload MP3 now!")

def upsert_contact(contact: Contact):
    # BigQuery
    rows = [contact.dict()]
    bq.insert_rows_json(f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}", rows)
    print(f"[DEBUG] Saved to BigQuery: {contact.id}")

    # Pinecone
    if contact.embedding and len(contact.embedding) == 768:
        try:
            index.upsert([
                (contact.id, contact.embedding, {
                    "name": contact.name or "",
                    "company": contact.company or "",
                    "deal_value": contact.deal_value or 0,
                    "notes": contact.notes or ""
                })
            ])
            print(f"[DEBUG] Upserted to Pinecone: {contact.id}")
        except Exception as e:
            print(f"[ERROR] Pinecone upsert failed: {e}")
    else:
        print(f"[WARN] Skipping Pinecone: embedding invalid")