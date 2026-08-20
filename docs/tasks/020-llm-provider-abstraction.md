# Task 020 — LLM provider abstraction

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 007

## Goal

Introduce the provider-agnostic interface that model-based evaluators
(Tasks 021, 022) will call.

## Deliverables

- `LLMJudgeProvider` Protocol (`async def evaluate(...) -> ...` — exact
  signature to be finalized at implementation time; stub and flag for
  verification against the chosen provider SDK rather than guessing its
  API).
- One concrete provider implementation (OpenAI, per the stack decision in
  [`../context/architecture.md`](../context/architecture.md#stack)) — the
  other providers (Anthropic, Gemini) stay interface-only until needed.
- Unit tests against a mocked provider; no real API calls in standard CI.

## Acceptance criteria

- Swapping the concrete provider implementation requires no change to any
  evaluator code — only to the dependency wiring.
