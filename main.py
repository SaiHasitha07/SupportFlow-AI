"""Run from backend with python -m uvicorn app.main:app --reload."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agent_logic import process_customer_inquiry
from .kb_manager import kb_manager
from .models import AgentResponse, QueryRequest

app = FastAPI(
    title="SupportFlow-AI",
    version="1.0.0",
    description="Classify support inquiries, suggest answers and flag cases for review.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        f"http://{host}:{port}"
        for host in ("localhost", "127.0.0.1")
        for port in (5173, 3000)
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {"service": app.title, "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    """Report API liveness and lazy index state without calling external services."""
    return {"status": "ok", "index_loaded": kb_manager.index is not None}


@app.post("/chat", response_model=AgentResponse)
def chat(request: QueryRequest) -> AgentResponse:
    """Process one message. Escalation flags a case without creating a ticket."""
    # FastAPI runs synchronous handlers in a worker thread for blocking I/O.
    message, intent, escalate, reason, article, debug = process_customer_inquiry(
        request.query
    )
    return AgentResponse(
        message=message,
        intent=intent,
        escalate=escalate,
        escalation_reason=reason,
        kb_article_found=article,
        debug_info=debug,
    )
