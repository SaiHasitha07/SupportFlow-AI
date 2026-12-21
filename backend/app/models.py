"""SupportFlow-AI request and response schemas for POST /chat."""

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class QueryRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    query: str = Field(min_length=1, max_length=4000)
    session_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=128
    )


class KBArticle(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: str = Field(min_length=1)
    topic: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    score: FiniteFloat | None = None


class AgentResponse(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1)
    intent: str = Field(min_length=1)
    escalate: bool = Field(strict=True)
    escalation_reason: str | None = None
    kb_article_found: KBArticle | None = None
    debug_info: dict[str, object] | None = None
