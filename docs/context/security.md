# Security and operating boundaries

These are conditions for using the platform. Deployment controls must be
verified for each environment. The current FastAPI service does not authenticate
callers or enforce project permissions. The CLI can send an API key and the API
accepts a caller-supplied `created_by` label. Neither establishes caller identity.

## Access by environment

- **Isolated local development** may run without authentication only inside a
  documented, controlled boundary. Compose publishes on IPv4 loopback. Other
  host processes can still reach these ports.
- **Private remote and shared access** require protected transport, restricted
  ingress, authenticated attribution and authorization. Prefer established human
  identity providers and distinct, scoped automation identities. A gateway must
  propagate trustworthy identity and prevent direct access around it.
- **Shared projects** initially belong to one administrative organization.
  Project IDs provide no tenant isolation. Apply permissions consistently to
  all access paths, including results reached by run ID. Restrict raw evidence
  separately from summaries. Protect publication, execution, promotion,
  integration and credential management, deletion and release operations.

## Integrations and data

Operators approve adapters, destinations and credential references. Experiments
may supply only permitted parameters. Keep secrets out of datasets, experiment
definitions, evidence, logs and errors. Fail closed on unsafe configuration.

Distinguish the platform caller, required test principal, adapter identity and
effective consumer principal. Use approved logical identity mappings. Test data
cannot grant privileges. Require evidence of the effective principal before
drawing authorization conclusions. Confine `X-Dev-User` to explicitly controlled
local environments. The current Enterprise RAG adapter uses one configured
identity and does not enforce these mappings or the local-only restriction.

For initial experiments use approved fixtures, public information or explicitly
approved non-sensitive internal content. Check answers, retrieved documents,
prompts, evaluator inputs and outputs as well as questions. Sensitive workflows
require applicable privacy, regulatory, contractual and organizational controls.

Authorize application inference and judge disclosure separately for the provider,
model, data and purpose. Credentials alone grant no disclosure permission.
Minimize data and document redaction that affects measurement semantics. If
transmission is prohibited, retain the evidence gap. Never silently substitute
providers or scores.

Treat imported artifacts, generated text, metadata and provider responses as
untrusted data. Separate evaluator instructions from content. Validate structure,
numbers and semantic constraints. A valid schema cannot prove injection resistance.
Judges cannot change permissions, network access, obligations, baselines, policies
or authorizations. Artifacts must not supply executable code.

## Retention

Prefer sanitized [decision evidence](evaluation-integrity.md#preserve-what-supports-the-conclusion).
Keep raw content only for authorized purposes. Apply retention and authorized
deletion to logs, exports, caches and backups too. Preserve permitted audit
information and disclose any loss of reconstruction or replay capability.
Immutability does not require indefinite retention.

## Release authority

The platform is advisory. Before CI enforcement, protect policy selection and
publication, baseline promotion history and assessment records. Platform
unavailability cannot authorize a release. Apply separation of duties where
organizational policy requires it. Future authorized exceptions must reference
the exact release, assessment, violations, authority, justification, scope and
applicable expiry. Respect non-overridable rules and preserve the original
assessment. Accountable humans set risk tolerance.
