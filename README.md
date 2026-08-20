# llm-observability

A reusable, model-agnostic **LLM Evaluation Platform**: a shared service for
evaluating AI applications against versioned datasets, using pluggable
evaluators, tracked experiments, regression analysis, and release-quality
gates. The first real integration is an existing **Enterprise RAG**
application.

## Getting Started

> **Note:** Application code is not implemented yet. Task 001 (bootstrap) is
> next. See [`docs/execution/current_task.md`](docs/execution/current_task.md).

When Task 001 lands:

1. Clone this repository
2. Copy `.env.example` to `.env`
3. Run `docker compose up --build`
4. Verify with `curl localhost:8000/health`

Full walkthrough: [`docs/tutorials/getting-started.md`](docs/tutorials/getting-started.md)

## Documentation

Pick the doc type that matches your goal ([Diátaxis](https://diataxis.fr/)):

| Quadrant | Start here |
|---|---|
| **Tutorials** | [`docs/tutorials/getting-started.md`](docs/tutorials/getting-started.md) |
| **How-To** | [`docs/how-to/troubleshooting.md`](docs/how-to/troubleshooting.md) |
| **Reference** | [`docs/reference/glossary.md`](docs/reference/glossary.md) |
| **Explanation** | [`docs/context/product.md`](docs/context/product.md) |

Full index: [`docs/README.md`](docs/README.md)

## For implementers

Internal docs for developers and AI agents building the platform:

- **Active task:** [`docs/execution/current_task.md`](docs/execution/current_task.md)
- **Task specs:** [`docs/tasks/`](docs/tasks/)
- **Working rules:** [`docs/standards/ai_agent_rules.md`](docs/standards/ai_agent_rules.md)
- **Doc standards:** [`docs/standards/documentation.md`](docs/standards/documentation.md)

## Contributing

Work proceeds one task at a time. Before starting:

1. Read [`docs/execution/current_task.md`](docs/execution/current_task.md)
2. Follow [`docs/standards/ai_agent_rules.md`](docs/standards/ai_agent_rules.md)
3. Update docs in the same PR when behavior or workflow changes
