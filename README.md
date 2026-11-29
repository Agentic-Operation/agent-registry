# Agent Registry

Production Agent Card Registry for Spec-445. Implements the API contract canonically defined in
[agent-discovery-card/api/openapi/registry-api.yaml](https://github.com/Agentic-Operation/agent-discovery-card/blob/main/api/openapi/registry-api.yaml):
card register (validated via agent-conformance), search by skill/autonomy/impact/status, versioned GET,
integrity verify, per-environment instance registration (`environment-instances`), WoA discovery at
`/.well-known/woa.json`.

- Run: `python src/registry/registry.py --port 8080 --store cards.json` (needs an `agent-conformance`
  checkout for validators: `AGENT_CONFORMANCE=/path/to/agent-conformance`)
- Tests: `pytest tests` (smoke-registers the worked example card from agent-discovery-card@main)
- Spec repos: agent-profile-management · agent-bootstrap-management · agent-discovery-card · docs: agent-standard-docs
- License: Apache-2.0

## Trust model alignment

Trust in Agentic Operations is a contextual, time-bounded, evidence-dependent and revocable decision — not a permanent property of an agent. This registry implements the **Identity and Provenance** aspect of the [Agentic Operations Trust Model](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-TM-001-agentic-operations-trust-model.md): card registration, integrity verification and per-environment instance records establish which agent version is deployed where. Registration and discovery are not authorization; a registered card grants nothing. Binding invariant: **Contextual Authorization** — possession of a discoverable capability does not authorize execution.

Org-level definition: the [trust model section of the organization profile](https://github.com/Agentic-Operation#the-agentic-operations-trust-model) · [AO-TM-001](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-TM-001-agentic-operations-trust-model.md).
