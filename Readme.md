# SupportFlow-AI

[![SupportFlow CI](https://github.com/SaiHasitha07/SupportFlow-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/SaiHasitha07/SupportFlow-AI/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![React](https://img.shields.io/badge/React-19-087EA4)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)

SupportFlow-AI helps a support agent decide **what to reply and when to ask a person to step in**. Enter a customer message to see a suggested response alongside its intent, sentiment, urgency and any matching knowledge article.

For example, “How do I reset my password?” can surface a reset guide. “My account was hacked” calls for urgent review even if a password article looks relevant.

[Run locally](#run-locally) · [Try the API](#try-the-api) · [Explore the knowledge base](backend/data/knowledge_base.json) · [View tests](backend/tests/test_agent.py)

## Try these scenarios

Choose a sample in the dashboard or enter your own fictional message. Click **Draft reply**, then inspect the analysis panel. Select an earlier reply to revisit its result.

| Customer message | What to look for |
| --- | --- |
| How do I reset my password? | A matching article, its text and cosine similarity when search succeeds |
| Can I get a quote for 25 seats? | A sales follow-up flag and a request for team size and use case |
| Please add dark mode to exported reports. | A suggestion saved to the local feature log when classified as a feature request |
| I need a human agent. | A review flag with the reason for escalation |

Each message is processed independently. The dashboard keeps the current history in memory. It does not send replies, create external tickets or contact a salesperson.

## How a message moves through the system

```mermaid
flowchart TD
    UI[React dashboard] --> API[FastAPI validates the message]
    API --> LLM[Ollama classifies intent and sentiment]
    LLM -->|Valid result| R{Routing rules}
    LLM -->|Timeout or invalid output| F[Keyword fallback]
    F --> R
    R -->|Urgent or human requested| H[Flag for review]
    R -->|Sales lead| H
    R -->|Feature request| L[Local feature log]
    R -->|Support question| K[MiniLM embeddings and FAISS search]
    K -->|Match| A[Suggest article answer]
    K -->|Weak match or search failure| H
```

- **Classification** uses Phi-3 Mini through Ollama. Pydantic checks the model output before routing. The dashboard shows whether Ollama or fallback rules supplied the classification.
- **Retrieval** indexes 20 article titles and 60 question variants with Sentence Transformers. FAISS compares normalized vectors by inner product. The chat route accepts a top match at a cosine similarity of 0.70 or higher. This score measures text similarity, not the probability that the answer is correct.
- **Review** takes priority over automatic replies for explicit human requests, urgent issues and very negative sentiment. The dashboard shows the reason for the flag.

## Run locally

Use Python 3.12, Node.js 24 with npm, and [Ollama](https://ollama.com/download). Start Ollama and download the classifier once with `ollama pull phi3:mini`. The first knowledge search also downloads `sentence-transformers/all-MiniLM-L6-v2` and may take longer than later searches.

Clone the project or extract the ZIP from GitHub.

```bash
git clone https://github.com/SaiHasitha07/SupportFlow-AI.git
cd SupportFlow-AI
```

### Terminal 1 · Backend

From the repository root, create a virtual environment.

```bash
cd backend
python -m venv .venv
```

Activate it with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS and Linux. If your system uses `python3`, use that command to create the environment.

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Terminal 2 · Dashboard

Open another terminal at the repository root.

```bash
cd frontend
npm install
npm run dev
```

Open [the dashboard](http://localhost:5173). Vite forwards requests from `/api/chat` to FastAPI at `http://127.0.0.1:8000/chat`.

## Try the API

Open [Swagger UI](http://127.0.0.1:8000/docs), expand **POST /chat**, select **Try it out**, paste this request and click **Execute**.

```json
{
  "query": "I need a human agent."
}
```

Look for `"escalate": true` and the reason `Customer requested a human.` The [health endpoint](http://127.0.0.1:8000/health) reports API availability and whether the search index has loaded. It does not check Ollama.

## Tests and continuous integration

From the backend folder with the virtual environment active, run the 15 tests.

```bash
python -m pip install "httpx>=0.28,<1"
python -m unittest discover -s tests -v
```

The [GitHub Actions workflow](.github/workflows/tests.yml) runs backend tests and builds the React dashboard on pushes and pull requests. Tests use FastAPI and FAISS with simulated model responses and embeddings. They check routing, validation, article mapping and failure handling. Live model accuracy remains unevaluated.

## Demo data and privacy

Use fictional messages. The demo has no authentication. Feature requests can write up to 300 characters to `backend/data/feature_requests.log`. Redaction is partial, and **Clear session** only clears the dashboard. Keep logs out of Git and verify the sample support guidance before adapting it for real customers.

## Author

**Sai Hasitha Kummari** · [GitHub](https://github.com/SaiHasitha07) · [Email](mailto:hasithasweetu@gmail.com)
