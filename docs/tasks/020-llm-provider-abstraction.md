# Task 020 — LLM provider abstraction

> **Audience:** Implementers and AI agents only.

Status: done
Depends on: Task 007

## Goal

Introduce the provider-agnostic interface that model-based evaluators
(Tasks 021, 022) will call.

## Deliverables

- `LLMJudgeProvider` Protocol with immutable structured `JudgeRequest` and
  `JudgeResponse` values.
- One concrete provider implementation (OpenAI, per the stack decision in
  [`../context/architecture.md`](../context/architecture.md#stack)) — the
  other providers (Anthropic, Gemini) stay interface-only until needed.
- Unit tests against a mocked provider; no real API calls in standard CI.

## Acceptance criteria

- Swapping the concrete provider implementation requires no change to any
  evaluator code — only to the dependency wiring.

## Implementation note

The concrete adapter uses the OpenAI Responses REST endpoint through the
existing `httpx` runtime dependency. Its complete request mapping is exercised
against a mock transport, so standard tests make no provider calls and require
no API key.
