# Spec 5.1 - config/agents.yaml (7 agents)

- **Phase:** 5 - Hybrid orchestration
- **Status:** IMPLEMENTED by Claude in-session
- **File:** `src/product_discovery/config/agents.yaml`

## Objective
Define all 7 agents (role/goal/backstory) per PROJECT_PLAN.md §4: market research, competitive intel,
voice-of-customer, requirements analyst (BA), backlog specialist, report writer, and the
Critic / red-team reviewer. Placeholders like `{product_name}` interpolate from kickoff inputs.

## Acceptance criteria
- [x] 7 agents defined with distinct, role-appropriate role/goal/backstory.
- [x] The Critic's backstory is adversarial ("find what is wrong, not to praise"; calibrated confidence).
- [x] Loads via `yaml.safe_load` (verified: 7 keys).

## Result
PASS (2026-06-17): `agents/tasks loaded: 7 / 7`. See `spec-5.review.md`.
