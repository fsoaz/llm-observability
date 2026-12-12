# Testing Standards

> **Audience:** Implementers and AI agents only.

Every implementation task must include tests — see the
[Definition of Done](ai_agent_rules.md#definition-of-done).

## Unit tests

Cover: metric formulas, evaluator behavior, value objects, quality-gate
rules, regression detection, cost calculations. These must run without any
external API or database.

## Evaluation methodology

Establish expected results independently of the code under test. Use hand
calculations, boundary cases and controlled degradations. For example, with
gold IDs A and B and retrieved IDs C, A, A, Recall@3 is 1/2 and reciprocal
rank is 1/2. Check duplicate handling, empty populations, units, direction,
denominators, applicability and exclusions. Use property tests where invariants
justify them. Verify the [target decision table](../context/evaluation-integrity.md#assess-technical-eligibility)
as those guarantees are implemented, including simultaneous violations and gaps.
Keep synthetic verification separate from real experimental evidence.

## Integration tests

Exercise affected PostgreSQL repositories, application orchestration, adapters,
API and CLI contracts, including failures and security boundaries. Require a
deterministic end-to-end check of critical evaluation workflows. Add regression
tests for corrected defects. For schema changes verify Alembic initialization
from empty and applicable upgrades. The [fixture](../../tests/integration/conftest.py)
creates ORM tables directly, so a passing fixture run cannot verify migrations.

Verify the actual server and database before setting
`TEST_DATABASE_URL`. Use only a separate disposable `postgresql+asyncpg`
database whose name ends in `_test`. The fixture verifies the parsed name
and server database, creates a unique schema per test and rolls back the
transaction on connection close. The test role needs schema creation rights.
CI separately runs `alembic upgrade head` and `alembic check` on its fresh service.
Never rely on that guard to protect development, shared or production data.

## LLM judge tests

Mock providers in ordinary CI. Obtain explicit authorization for live
validation and record it separately. Use reference cases and human comparison
to calibrate semantic judgments. Successful transport and schema validation
alone cannot demonstrate judge reliability.

## Non-functional requirements

Check affected [evidence guarantees](../context/evaluation-integrity.md),
[execution limits and duplicate handling](../context/operations.md#execution-and-cost-targets)
and [security boundaries](../context/security.md). Include redaction of sensitive
data from logs and errors. Add performance tests for demonstrated constraints.
Use line and branch coverage where practical to locate gaps. No global coverage
threshold replaces explicit verification of critical behavior.
