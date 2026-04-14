# ADR 002: Modular Validation Pipelines and Pure Immutable States

## Context
The monolithic testing and validation logic created a risk of deployment bottlenecks and opaque failure states.

## Decision
1. All Quality Assurance runs through isolated Pytest nodes.
2. The Engine output is tracked immutably against a `Golden Baseline` to prevent mathematical regression of Strategy Edge.
3. Every Operational modification requires an explicit `Change Request` signed and hashed.

## Consequences
- Requires strict adherence to `cr_validator.py` before `Promote_to_prod`.
- Guarantees Institutional safety.
