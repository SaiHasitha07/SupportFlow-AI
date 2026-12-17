# Hasitha SupportFlow — AI Customer Support Platform

An intelligent customer support platform built by **Hasitha** that automates the initial stages of customer inquiry processing — classifying intent, analyzing sentiment, retrieving knowledge via semantic search (FAISS), drafting responses, and escalating to human agents when needed.

---

## Overview

Hasitha SupportFlow receives customer queries and autonomously:

1. **Classifies** the intent of the inquiry (`Technical Support`, `Product Feature Request`, `Sales Lead`, or `General Inquiry`)
2. **Analyzes** customer sentiment to detect frustration or urgent issues
3. **Acts** on the classification (semantic knowledge search, feature logging, lead capture)
4. **Drafts** a tailored preliminary response
5. **Escalates** to a human agent when necessary

Everything runs out of the box with pure Python and local semantic vector search — no external API keys required.

---

## Features

- **Intent Classification & Sentiment Analysis** — Automatically categorizes incoming queries and flags urgent or negative messages.
- **Semantic Knowledge Base Search** — Uses FAISS and `sentence-transformers` (`all-MiniLM-L6-v2`) to match support questions with relevant solutions.
- **Automated Feature Logging** — Extracts feature suggestions and logs them to `backend/data/feature_requests.log`.
- **Smart Escalation Logic** — Routes unresolved or high-priority inquiries to human support agents.
- **Interactive Chat Interface** — React + Chakra UI frontend displaying drafted responses, intent, escalation status, and debug metrics.

---

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **Search & NLP:** FAISS (`faiss-cpu`), `sentence-transformers`
- **Frontend:** React.js, Chakra UI, Axios


## Project Structure

```text
SupportFlow-AI/
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI routes and startup lifecycle
│   │   ├── agent_logic.py      # Intent classification, sentiment analysis, and routing
│   │   ├── kb_manager.py       # FAISS index builder and semantic search
│   │   └── models.py           # Pydantic request/response schemas
│   ├── data/
│   │   ├── knowledge_base.json # Support knowledge base entries
│   │   └── feature_requests.log# Auto-logged customer feature requests
│   └── requirements.txt
├── frontend/
│   ├── public/                 # Static assets & index.html
│   ├── src/                    # React source code
│   └── package.json
├── .gitignore
└── README.md
```

---

## Setup & Installation

### 1. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### 2. Frontend

```bash
cd frontend
npm install
npm start
```

---

## Author

**Hasitha**  
GitHub: `SaiHasitha07`  
Email: `hasithasweetu@gmail.com`

