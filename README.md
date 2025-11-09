# Zero-Click CRM  
**AI-Powered Sales Automation – No Typing. No Clicks.**

![Zero-Click CRM](https://via.placeholder.com/1200x600.png?text=Zero+Click+CRM+Demo)  
*Auto-fill your CRM from **voice notes**, **emails**, and **Gmail** — **zero clicks**.*

---

## The Problem  
Sales reps spend **70% of their time on data entry**, not selling.  
Leads get lost in voice notes, emails, and overflowing inboxes.  
Traditional CRMs are **click-heavy, slow, and hated**.

---

## The Solution  
**Zero-Click CRM** uses **AI to listen, read, and organize** — **automatically**.

| You Do | AI Does |
|-------|--------|
| Record a call | Extracts name, deal, next step |
| Paste an email | Fills CRM fields |
| Receive Gmail | Imports as lead |
| Ask “deals over $100k?” | Shows results + chart |

---

## Features  

| Feature | Description |
|--------|-------------|
| **Voice → CRM** | Record → AI transcribes & extracts |
| **Email → CRM** | Paste or forward → auto-structured |
| **Gmail Auto-Poll** | New emails → instant CRM leads |
| **AI Search** | Ask in plain English → get answers |
| **Real-time Charts** | Deal distribution at a glance |
| **Fallback Safe** | Works even if one AI fails |

---

## Tech Stack  

| Layer | Tech |
|------|------|
| **Backend** | FastAPI (Python) |
| **Frontend** | Streamlit |
| **Speech** | OpenAI Whisper |
| **NLP** | Google Gemini |
| **Vector DB** | **Pinecone** |
| **Embeddings** | OpenAI `text-embedding-3-small` |
| **Storage** | Google BigQuery |
| **Gmail** | Gmail API + OAuth |
| **Dev Tunnel** | Ngrok |

> **All in <1000 lines. Runs locally. Free tier.**

---

## How It Works  

```mermaid
graph TD
    A[Voice Note] --> B(Whisper)
    C[Email] --> D(Gemini)
    E[Gmail] --> F(Gmail API)
    B --> G[Extract: name, deal, next step]
    D --> G
    F --> G
    G --> H[Pinecone + BigQuery]
    I[Search: "deals over $100k"] --> H --> J[Results + Chart]
```

---

## Demo (30 Seconds)  

1. **Record**: “Hi, I'm Priya from Stripe. $1.5M deal. Demo next week.”  
2. **Paste**: Email from Rajesh → $120k  
3. **Gmail Poll** → Auto-imports  
4. **Search**: “deals over $100k?” → **Shows 2 contacts + chart**  
5. **Close**: “Zero clicks. AI wins.”

---

## Why It Wins  

| vs Traditional CRM | Zero-Click CRM |
|-------------------|----------------|
| 5 clicks to add lead | **0 clicks** |
| Manual Gmail import | **Auto-sync** |
| Filter hell | **Ask in English** |
| $10K/year | **Free tier** |
| 100K lines | **<1000 lines** |

---

## Setup (5 Minutes)  

```bash
# 1. Clone
git clone https://github.com/yourname/zero-click-crm
cd zero-click-crm

# 2. Install
pip install -r requirements.txt

# 3. Env
cp .env.example .env
# Add: OPENAI_API_KEY, GOOGLE_PROJECT_ID, PINECONE_API_KEY

# 4. Run
uvicorn app.main:app --reload
streamlit run streamlit_app.py
```

---

## Tags  
`#AI` `#CRM` `#Sales` `#VoiceAI` `#EmailAI` `#Gmail` `#Pinecone` `#Gemini` `#FastAPI` `#Streamlit` `#Hackathon` `#ZeroClick` `#NoCode`

---

## Built With ❤️ in a Hackathon  
**Zero-Click CRM** — **Because sales reps should sell, not type.**

---
**Reply `WIN`** to get the full repo, video, and pitch deck.
