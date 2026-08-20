# Task 019 — Retrieval phase

> **Audience:** Implementers and AI agents only.

Date: 2026-08-20
Status: retrieval comparison complete; generation/judge phase pending Tasks
020–022

## Research question

Does reranking improve retrieval quality enough to justify its added latency
and cost on `enterprise-rag-regression-v1`?

## Method

The sibling Enterprise RAG fixture corpus was rebuilt in an isolated,
migrated, and seeded PostgreSQL database. Fixtures passed through the real
parse, chunk, BGE-M3 embed, and search-index pipeline. Both configurations used
the application's real `retrieve()` implementation and real cross-encoder
reranker.

The harness reported 14 total cases. Retrieval metrics aggregate the 10 cases
with positive gold contexts; abstention and adversarial cases have no positive
gold context and are reported separately. The historical upstream JSON keys say
`@10`, but the harness scores the returned list supplied by `--top-k 5`; the
values below are therefore correctly labelled `@5`.

| Configuration | Strategy | Candidate pool | Final k |
|---|---|---:|---:|
| Baseline | `dense_only` | 5 requested | 5 |
| Candidate | `hybrid_rerank` | all available, at most 50 | 5 |

The planned candidate pool is 20. The upstream harness does not expose its
`retrieval_k` argument and defaults to 50. In this corpus, ACL filtering leaves
at most three chunks for the default principal and one for the legal principal,
so pools of 20 and 50 are observationally identical. This limitation must be
removed before using the experiment on a larger corpus.

## Real results

| Metric | Baseline | Reranker | Delta |
|---|---:|---:|---:|
| Recall@5 | 0.900 | 0.900 | 0.000 |
| MRR | 0.900 | 0.900 | 0.000 |
| NDCG@5 | 0.900 | 0.900 | 0.000 |
| Injection exclusion rate | 1.000 | 1.000 | 0.000 |
| Faithfulness | pending | pending | — |
| Answer relevance | pending | pending | — |
| p50 / p95 generation latency | pending | pending | — |
| Average generation cost | pending | pending | — |

Every scored slice was unchanged. The known historical-version case
`ver-002` remained the only missed positive-gold case because the current
retrieval contract does not support its `as_of` date. Reranking changed the
ordering of some non-gold chunks but did not change any scored outcome.

## Conclusion

The current corpus provides no retrieval-quality evidence that justifies
reranking. This is not yet a complete cost/quality decision: the corpus is too
small to exercise a 20-document candidate pool, and generation/judge metrics
cannot run until the provider and judge evaluators in Tasks 020–022 exist.

Task 019 must resume after those prerequisites. No placeholder judge, latency,
or cost values may be inserted into the comparison.
