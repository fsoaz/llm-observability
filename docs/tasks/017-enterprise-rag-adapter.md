# Task 017 — Enterprise RAG adapter

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 014

## Goal

Integrate the existing Enterprise RAG application as the platform's first
real `ApplicationRunner` (Pull mode).

## Deliverables

- An `ApplicationRunner` implementation that calls the Enterprise RAG
  application and returns query, answer, retrieved contexts, context IDs,
  latency, and token usage as an `ApplicationExecution`.
- **Do not duplicate the Enterprise RAG application's business logic** —
  this adapter only calls it and shapes its response for the platform.
- Integration test against a real (or realistically faked) Enterprise RAG
  instance.

## Acceptance criteria

- Running the engine against a small dataset with this adapter produces
  real `EvaluationCase` objects with populated retrieval and generation
  fields, without reimplementing any RAG logic inside the platform.
