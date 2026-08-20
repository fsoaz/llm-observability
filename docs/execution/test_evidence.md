# Test Evidence

> **Audience:** Implementers and AI agents only.

Command output / results proving each task's Definition of Done was met
(see [`../standards/ai_agent_rules.md`](../standards/ai_agent_rules.md#definition-of-done)).
One section per task, added when the task is actually implemented and
tested — do not pre-fill entries for work that hasn't happened yet.

## Format

```
## Task NNN — <title>
Date: <date>

$ uv run pytest -v
<relevant output / pass count>

$ uv run ruff check .
<result>

$ uv run mypy src
<result>
```

No test evidence has been recorded yet — no code exists in this repository.
