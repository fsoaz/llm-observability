"""HTTP adapter for the Enterprise RAG chat API."""

from decimal import Decimal, InvalidOperation
from math import isfinite
from time import perf_counter
from typing import Literal

import httpx
from pydantic import BaseModel, Field, JsonValue, ValidationError

from src.application.evaluation_engine import ApplicationExecution
from src.config import Settings
from src.domain.test_cases import TestCase

RetrievalStrategy = Literal[
    "dense_only",
    "lexical_only",
    "hybrid_rrf",
    "hybrid_rerank",
]


class EnterpriseRAGContractError(ValueError):
    """Raised when Enterprise RAG returns an incomplete or invalid contract."""


class _Event(BaseModel):
    event: str
    data: dict[str, JsonValue]


class _ChatResponse(BaseModel):
    events: list[_Event]


class _Usage(BaseModel):
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    cache_read_input_tokens: int = Field(ge=0)
    cost_usd: str
    model: str = Field(min_length=1)


class _Done(BaseModel):
    query_id: str = Field(min_length=1)


class _Citation(BaseModel):
    chunk_id: str = Field(min_length=1)
    cited_text: str


class _QueryResponse(BaseModel):
    id: str
    question: str
    answer_text: str | None
    groundedness_verdict: str | None
    citation_coverage: float | None
    retrieved_chunk_ids: list[str]
    citations: list[_Citation]


class EnterpriseRAGRunner:
    """Call Enterprise RAG and shape its response for the evaluation engine."""

    def __init__(
        self,
        *,
        base_url: str,
        strategy: RetrievalStrategy = "hybrid_rrf",
        timeout_seconds: float = 60.0,
        provider: str = "anthropic",
        bearer_token: str | None = None,
        dev_user: str | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        if bool(bearer_token) == bool(dev_user):
            raise ValueError("configure exactly one of bearer_token or dev_user")
        if not base_url.strip():
            raise ValueError("base_url must not be empty")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        if not provider.strip():
            raise ValueError("provider must not be empty")

        self.base_url = base_url.rstrip("/")
        self.strategy = strategy
        self.timeout_seconds = timeout_seconds
        self.provider = provider
        self.transport = transport
        self.headers = (
            {"Authorization": f"Bearer {bearer_token}"}
            if bearer_token
            else {"X-Dev-User": dev_user or ""}
        )

    @classmethod
    def from_settings(cls, settings: Settings) -> "EnterpriseRAGRunner":
        """Build an adapter from environment-backed application settings."""

        if settings.enterprise_rag_base_url is None:
            raise ValueError("ENTERPRISE_RAG_BASE_URL is not configured")
        token = (
            settings.enterprise_rag_bearer_token.get_secret_value()
            if settings.enterprise_rag_bearer_token is not None
            else None
        )
        return cls(
            base_url=settings.enterprise_rag_base_url,
            bearer_token=token,
            dev_user=settings.enterprise_rag_dev_user,
            strategy=settings.enterprise_rag_strategy,
            timeout_seconds=settings.enterprise_rag_timeout_seconds,
            provider=settings.enterprise_rag_provider,
        )

    async def execute(self, test_case: TestCase) -> ApplicationExecution:
        started = perf_counter()
        async with httpx.AsyncClient(
            base_url=self.base_url,
            headers=self.headers,
            timeout=self.timeout_seconds,
            transport=self.transport,
        ) as client:
            chat_response = await client.post(
                "/api/v1/chat/completions",
                json={
                    "question": test_case.input,
                    "stream": False,
                    "strategy": self.strategy,
                },
            )
            chat_response.raise_for_status()
            chat = self._validate(_ChatResponse, chat_response.json())
            self._reject_error_event(chat.events)
            usage = self._single_event(chat.events, "usage", _Usage)
            done = self._single_event(chat.events, "done", _Done)

            query_response = await client.get(f"/api/v1/queries/{done.query_id}")
            query_response.raise_for_status()
            query = self._validate(_QueryResponse, query_response.json())

        if query.question != test_case.input:
            raise EnterpriseRAGContractError(
                "Enterprise RAG query does not match the requested test case"
            )
        if query.id != done.query_id:
            raise EnterpriseRAGContractError(
                "Enterprise RAG query ID does not match the completion event"
            )

        try:
            estimated_cost = float(Decimal(usage.cost_usd))
        except (InvalidOperation, ValueError) as exc:
            raise EnterpriseRAGContractError(
                "Enterprise RAG usage cost is not a valid decimal"
            ) from exc
        if not isfinite(estimated_cost) or estimated_cost < 0:
            raise EnterpriseRAGContractError(
                "Enterprise RAG usage cost must be finite and non-negative"
            )
        citation_text_by_id = {
            citation.chunk_id: citation.cited_text for citation in query.citations
        }
        contexts = [
            citation_text_by_id[chunk_id]
            for chunk_id in query.retrieved_chunk_ids
            if chunk_id in citation_text_by_id
        ]

        return ApplicationExecution(
            actual_output=query.answer_text,
            retrieved_context_ids=query.retrieved_chunk_ids,
            retrieved_contexts=contexts,
            metadata={
                "total_ms": (perf_counter() - started) * 1000,
                "provider": self.provider,
                "model": usage.model,
                "input_tokens": usage.input_tokens,
                "output_tokens": usage.output_tokens,
                "cached_tokens": usage.cache_read_input_tokens,
                "estimated_cost_usd": estimated_cost,
                "enterprise_rag_query_id": query.id,
                "retrieval_strategy": self.strategy,
                "groundedness_verdict": query.groundedness_verdict,
                "citation_coverage": query.citation_coverage,
            },
        )

    @staticmethod
    def _single_event[T: BaseModel](
        events: list[_Event],
        event_name: str,
        model: type[T],
    ) -> T:
        matches = [event for event in events if event.event == event_name]
        if len(matches) != 1:
            raise EnterpriseRAGContractError(
                f"Enterprise RAG response must contain one {event_name} event"
            )
        return EnterpriseRAGRunner._validate(model, matches[0].data)

    @staticmethod
    def _reject_error_event(events: list[_Event]) -> None:
        if any(event.event == "error" for event in events):
            raise EnterpriseRAGContractError(
                "Enterprise RAG returned an error event"
            )

    @staticmethod
    def _validate[T: BaseModel](model: type[T], value: object) -> T:
        try:
            return model.model_validate(value)
        except ValidationError as exc:
            raise EnterpriseRAGContractError(
                "Enterprise RAG response does not match its API contract"
            ) from exc
