# Hasitha SupportFlow — AI Customer Support Platform

An intelligent, agentic customer support platform built by **Hasitha** that automates the initial stages of customer inquiry processing — classifying intent, analyzing sentiment, retrieving knowledge via RAG, drafting responses, and escalating to human agents when needed. Powered by a local LLM via [Ollama](https://ollama.com) and semantic search via FAISS.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup & Installation](#setup--installation)
- [Running the Application](#running-the-application)
- [Usage](#usage)
- [Knowledge Base](#knowledge-base)
- [Customization](#customization)
- [Author](#author)

---

## Overview

Hasitha SupportFlow receives customer queries and autonomously:

1. **Classifies** the intent of the inquiry
2. **Analyzes** customer sentiment to detect frustration or urgent issues
3. **Acts** on the classification (semantic knowledge search, feature logging, lead capture)
4. **Drafts** a tailored preliminary response
5. **Escalates** to a human agent when necessary

All NLP and vector search tasks run locally — no external paid API keys required.

---

## Features

### Intent Classification
Incoming inquiries are categorized into one of four types:

| Intent | Description |
|---|---|
| 🔧 Technical Support | Issues, bugs, and how-to questions |
| 💡 Product Feature Request | Suggestions for new platform features |
| 💼 Sales Lead | Purchase interest and enterprise pricing inquiries |
| 💬 General Inquiry | Everything else |

### Intelligent Actions per Intent
- **Technical Support** — Searches the knowledge base using RAG (Retrieval-Augmented Generation) and returns relevant solutions.
- **Feature Requests** — Extracts the core feature summary and logs it to `backend/data/feature_requests.log`.
- **Sales Leads** — Gathers missing qualification details (such as company name) before handing off to sales.

### Escalation Logic
Human escalation is automatically triggered when:
- The knowledge base search returns no high-confidence match
- Customer sentiment is detected as `very negative`
- A sales inquiry has gathered initial qualification info and is ready for a representative

### Other Highlights
- 🧠 **Local LLM** via Ollama (`phi3:mini`) — runs privately and offline
- 🔍 **Semantic Search** with FAISS + `sentence-transformers` (`all-MiniLM-L6-v2`)
- 🖥️ **React Frontend** with Chakra UI for a clean support chat interface
- 🪲 **Debug Panel** showing detected intent, sentiment, KB similarity scores, and escalation reasoning
---

## Tech Stack

### Backend

| Technology | Purpose |
|---|---|
| Python 3.8+ | Core language |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| Ollama (`phi3:mini`) | Local LLM inference |
| `sentence-transformers` | Text embeddings |
| `faiss-cpu` | Vector similarity search |
| Pydantic | Data validation |
| Requests | HTTP client for Ollama |

### Frontend

| Technology | Purpose |
|---|---|
| React.js | UI framework |
| Chakra UI | Component library & styling |
| Axios | API communication |

---

## Project Structure

```text
hasitha-supportflow/
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI routes and startup lifecycle
│   │   ├── agent_logic.py      # Intent classification, sentiment analysis, and routing
│   │   ├── kb_manager.py       # FAISS index builder and semantic search
│   │   └── models.py           # Pydantic request/response schemas
│   ├── data/
│   │   ├── knowledge_base.json # Support knowledge base entries
│   │   └── feature_requests.log# Auto-logged customer feature requests
│   ├── venv/                   # Python virtual environment (git-ignored)
│   └── requirements.txt
├── frontend/
│   ├── public/                 # Static assets & index.html
│   ├── src/                    # React source code
│   ├── node_modules/           # Node dependencies (git-ignored)
│   └── package.json
├── .gitignore
└── README.md
```

---

## Prerequisites

- **Python** 3.8 or higher
- **Node.js** LTS (includes npm)
- **Ollama** — download from [https://ollama.com](https://ollama.com)
- **Git**
---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com<your-username>/hasitha-supportflow.git
cd hasitha-supportflow
```

### 2. Set Up Ollama

Ensure Ollama is installed and running, then pull the required model:

```bash
ollama pull phi3:mini
```

> **Note:** Start the Ollama server with `ollama serve` if it is not already running in the background.

### 3. Set Up the Backend

```bash
cd backend
python3 -m venv venv

# Activate — macOS/Linux
source venv/bin/activate

# Activate — Windows (Command Prompt)
venv\Scripts\activate.bat

# Activate — Windows (PowerShell)
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 4. Set Up the Frontend

```bash
cd ../frontend
npm install
```

---

## Running the Application

Open **two terminals** — one for the backend and one for the frontend.

### Terminal 1 — Start the Backend

From `hasitha-supportflow/backend/` with your virtual environment active:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

The API will be available at: **http://localhost:8000**

### Terminal 2 — Start the Frontend

From `hasitha-supportflow/frontend/`:

```bash
npm start
```

The platform will open at: **http://localhost:3000**

---

## Usage

1. Open **http://localhost:3000** in your browser.
2. Enter a customer inquiry into the chat box and press **Enter** or click **Send**.
3. Hasitha SupportFlow will process the inquiry and return:
   - The **drafted response**
   - Detected **intent** and **sentiment**
   - **Escalation status** and reasoning
   - **Debug information** (KB similarity score and matched article)

---

## Knowledge Base

The knowledge base is stored at `backend/data/knowledge_base.json`. You can add or update articles at any time; the backend automatically embeds and indexes all entries into FAISS on startup.

---

## Customization

| What | Where |
|---|---|
| Change the LLM model | `backend/app/agent_logic.py` → `OLLAMA_MODEL_NAME` |
| Edit knowledge base entries | `backend/data/knowledge_base.json` |
| Adjust similarity threshold & escalation rules | `backend/app/agent_logic.py` |
| Modify UI components | `frontend/src/` |

---

## Author

**Hasitha**  
Contact: `hasithasweetu@gmail.com`
