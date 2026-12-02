# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Added

- Apache License 2.0 (`LICENSE`)
- GitHub Actions CI workflow (`.github/workflows/ci.yml`) validating formatting,
  linting, strict typing, and PostgreSQL 17 integration tests
- Installed `llmeval run`, `compare`, and `gate` commands with stable CI exit
  codes, strict policy loading, project validation, and HTTP delegation
- Strict YAML/JSON quality policies, structured release-gate violations,
  independent security limits, and persisted run gate endpoint
- Decimal-safe per-metric regression detection over persisted aggregate runs,
  active-baseline validation, configurable thresholds, and comparison API
- Single active project baseline with completed-run promotion, atomic
  replacement, ownership validation, migration, and REST endpoints
- Independent `AnswerRelevanceEvaluator` with strict normalized scoring,
  bounded reason codes, full judge provenance, and faithful-but-evasive coverage
- Structured `FaithfulnessEvaluator` with local claim-support scoring, concise
  evidence references, complete judge provenance, and mocked-provider coverage
- Provider-agnostic LLM judge protocol and structured request/response values,
  plus a strict OpenAI Responses API adapter with mocked contract coverage
- First real Enterprise RAG retrieval comparison: vector-only versus hybrid
  reranking on the isolated 14-case corpus, with measured results and explicit
  pending judge/generation metrics
- Versioned `enterprise-rag-regression-v1` manifest containing all 14 genuine
  upstream golden cases, six-category coverage, provenance, contract tests,
  and a transactional import workflow
- Enterprise RAG Pull-mode HTTP adapter for authenticated chat execution,
  authoritative query retrieval, usage/cost metadata, and env-based API wiring
- Per-metric run aggregation with mean, median, interpolated percentiles,
  success rate, and `GET /evaluation-runs/{run_id}/summary`
- Synchronous evaluation-run API for create/execute, run status, and ordered
  per-case results with configurable runner and evaluator-suite dependencies
- Pull-mode `EvaluationEngine` orchestration with application-runner adapters,
  durable result persistence, lifecycle updates, and per-evaluator isolation
- Injected provider/model pricing tables, token-based `CostEvaluator`, and
  request/successful-task/dataset cost aggregation
- Configurable `LatencyEvaluator` for six millisecond timing dimensions with
  average and linearly interpolated p50/p90/p95/p99 aggregation
- Deterministic `StructuredOutputEvaluator` with strict Pydantic validation,
  raw-JSON parsing, and normalized failure details
- Binary-relevance `NDCGEvaluator` supporting NDCG@1, @3, @5, and @10
- Deterministic `MRREvaluator` using the first relevant retrieved rank
- Deterministic `RetrievalRecallEvaluator` supporting Recall@1, @3, @5, and
  @10 with exhaustive edge-case coverage
- Application-agnostic `EvaluationCase`, `EvaluationResult`, and async
  `Evaluator` protocol
- Evaluation-result PostgreSQL schema with indexed run and test-case references
- Immutable EvaluationRun lifecycle with guarded pending, running, completed,
  failed, and cancelled transitions
- PostgreSQL evaluation-run persistence with status, timestamp, count, and
  target-integrity constraints
- Experiment domain, PostgreSQL JSONB persistence, migration, and
  create/list/detail APIs
- Reproducible experiment metadata for git commit, prompt version, model, and
  arbitrary nested configuration
- TestCase domain, PostgreSQL persistence, and `test_cases` migration with
  GIN-indexed JSONB tags
- Single and transactional bulk test-case creation plus tag-filtered listing
- Test-case validation, repository, bulk, API, and filtering coverage
- Immutable Dataset domain entity, versioned PostgreSQL persistence, and
  `datasets` table migration
- Dataset create/list/detail API endpoints with JSON metadata and duplicate
  version conflict handling
- Dataset immutability unit tests and disposable-PostgreSQL integration coverage
- Project domain entity, application use cases, PostgreSQL repository, and
  `projects` table migration
- Project create/list/detail API endpoints with validation and conflict handling
- Unit and disposable-PostgreSQL integration coverage for project workflows
- Python 3.12 FastAPI project managed with `uv`
- `GET /health` endpoint with async API coverage
- PostgreSQL and async Alembic bootstrap with an empty initial revision
- Multi-stage API image and local Docker Compose stack with health checks
- Ruff, mypy, pytest, and pytest-asyncio development tooling
- Diátaxis-aligned documentation structure under `docs/`
- Reference docs: glossary, metrics, API, domain model, evaluator contract,
  policies, CLI
- Tutorials: getting-started, first-evaluation, and baseline-and-gate
- How-to guides: troubleshooting, add-an-evaluator, integrate-an-application,
  configure-quality-gate, and run-from-ci
- Documentation standards (`docs/standards/documentation.md`)
- Expanded README with documentation map and implementer links

### Changed

- `docs/standards/conventions.md` and `docs/standards/api_rules.md` now
  link to reference docs as single source of truth
- `docs/context/architecture.md` domain model and evaluator sections
  consolidated into reference docs
