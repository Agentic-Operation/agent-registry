# Changelog

## [Unreleased]

### Added

- README trust-model alignment section mapping the registry (Identity & Provenance) to the Agentic Operations Trust Model (CR-AO-ORG-003).

### Changed

- License unified to Apache-2.0 (CR-AO-ORG-002).
- `tests/test_registry.py` re-based for AO-ATP-004 I-0: self-contained OpenDEA-referenced card fixture (no network fetch of the worked example), skill search by OpenDEA entity id, `AGENT_CONFORMANCE` locator for the re-based `card_validate`, and a registration-rejection test proving legacy-shaped skill ids are refused (422) by the registration gate.

### Added (Phase 2 reshape)
- Registry service moved here from agent-discovery-card/integrations/registry (API contract stays
  canonical in agent-discovery-card), plus pytest smoke test and CI.
