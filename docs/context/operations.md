# Development and operations

## Operating model

The primary development environment is Fedora Linux, Podman with Compose,
Python 3.12, uv and VS Code on a Ryzen 5 workstation with 16 GB RAM. Keep
the [local workflow](../tutorials/getting-started.md) lightweight. Docker
Desktop is unnecessary. Verify other runtimes before claiming support.

Cloud integration and portfolio validation use independently operated
evaluation and consumer environments. Confirm actual topology, access controls,
provider permissions and resource limits before use. Prefer approved fixtures,
known identities and predictable side effects. Enterprise RAG chat can persist
queries and incur charges. See [security prerequisites](security.md).

Prefer portable containers and managed services where their cost and maintenance
fit a single operator. Retain repository CI for software checks. Version deployment
artifacts when useful for reproducibility. High availability, dedicated monitoring,
distributed scheduling and extensive infrastructure automation need demonstrated
operational demand.

## Configuration and persistence

Use [the non-secret environment example](../../.env.example) as the settings
inventory. Use protected runtime settings in cloud deployments. Verify which
settings actually reach each process without printing secrets. The checked-in
[Compose service](../../docker-compose.yml) passes database and API settings
to the API container. It does not forward Enterprise RAG or OpenAI settings.
Host-side settings alone do not configure those integrations in the container.

Apply Alembic migrations explicitly and test initialization from an empty,
isolated database. Existing development data is disposable only in identified
environments with explicit authorization for destructive operations. Preserve
designated official evidence separately. Plan upgrades and tested recovery for
valuable data before relying on a persistent installation.

## Execution and cost targets

Start with one sequential run, one observation per configuration and a small
approved corpus. These are planning assumptions. Measure request duration,
hosting deadlines and resource use before moving to asynchronous submission
and status polling. Workers can share the codebase and storage. Introduce durable
recovery, cancellation or distributed execution only as workloads, isolation
or network boundaries require.

- Persist run identity and available observations. Identify interruptions.
  Define duplicate submission behavior and avoid holding database transactions
  across external calls. Manual recovery is acceptable initially.
- Record consequential attempts. Distinguish consumer retries from bounded
  infrastructure, application and evaluator retries controlled by the platform.
  Define observation selection in advance. Preserve unfavorable outcomes.
  Do not blindly repeat an operation whose outcome or charge is unknown.
  Planned repetitions produce separate observations.
- Establish timeouts, resource limits, concurrency and authorized expenditure
  before live work. Stop initiating chargeable work when the budget is exhausted.
  Expose missing work, sampling and truncation. Never shrink mandatory coverage
  silently. A shorter developer or CI suite must declare its own population.
- Separate consumer costs, judge costs and combined expenditure. Retain currency,
  model, pricing basis, retry usage and whether costs are reported or estimated.
  Record material cache state, request order, build and corpus identity.
  Measure application response, evidence collection, judge and overall execution
  time separately where observable. Treat small-sample percentiles as descriptive.

## Diagnostics

Today `GET /health` reports process availability only. Check database access
and migrations separately. Future readiness checks should address necessary
dependencies without invoking paid providers. Prefer correlated, sanitized logs
with request, run and case identifiers, timings and failure categories. Keep
operational diagnostics, security audit records and official evidence distinct.
