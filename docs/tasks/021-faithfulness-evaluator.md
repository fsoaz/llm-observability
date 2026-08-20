# Task 021 — FaithfulnessEvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 020

## Goal

First model-based evaluator: are the answer's claims supported by the
retrieved context?

## Deliverables

- Claim extraction → per-claim support judgment → supported/total claims
  score, using a structured judge response schema, temperature 0.
- Result shape includes claim-level detail, e.g.
  `{"score": 0.88, "claims": [{"claim": "...", "supported": true}]}`.
- Store only concise evaluator explanations/evidence references — never
  raw chain-of-thought from the judge model.
- Every result records `judge_provider`, `judge_model`,
  `judge_prompt_version`, `judge_temperature`, `judge_schema_version`
  (see [`../standards/conventions.md`](../standards/conventions.md#judge-configuration)).
- Unit tests with a mocked judge provider covering fully faithful, partially
  faithful, and unfaithful cases.

## Acceptance criteria

- Judge configuration is present on every stored result — tested
  explicitly, not just assumed.
