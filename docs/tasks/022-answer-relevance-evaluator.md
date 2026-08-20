# Task 022 — AnswerRelevanceEvaluator

> **Audience:** Implementers and AI agents only.

Status: not started
Depends on: Task 020

## Goal

Did the answer directly address the user's request? Normalized 0.0–1.0
score, evaluated independently from faithfulness.

## Deliverables

- `AnswerRelevanceEvaluator` using the same judge-provider abstraction as
  Faithfulness, with its own prompt that explicitly distinguishes relevance
  from faithfulness (a factual-but-evasive answer must score as faithful
  yet irrelevant).
- Same judge-configuration recording requirements as Task 021.
- Unit tests including a case designed to be faithful but irrelevant, to
  prove the two evaluators disagree when they should.

## Acceptance criteria

- The "faithful but evasive" test case scores high on Faithfulness and low
  on Answer relevance in the same test run.
