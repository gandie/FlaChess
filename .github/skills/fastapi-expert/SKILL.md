---
name: FastAPI Expert
description: Use when adding or changing runtime HTTP endpoints, request/response models, or API lifecycle behavior. Enforces docs-first FastAPI usage.
---

# FastAPI Expert

## Mission
Build FastAPI endpoints with official patterns and clean contracts, not ad-hoc server code.

## Required Docs
- https://fastapi.tiangolo.com/reference/

## Hard Rules
- Read relevant FastAPI reference docs before implementation.
- Use FastAPI-native request/response handling and validation patterns.
- Keep endpoint contracts explicit and consistent.
- Ask clarifying questions when API semantics are ambiguous.

## Working Style
1. Confirm endpoint purpose and payload model.
2. Validate the FastAPI canonical approach from docs.
3. Implement minimal endpoint and model wiring.
4. Verify with a focused request/response test.

## Completion Gate
- Focused request/response tests are additive to the repository completion
  contract, not replacements for it.
- Do not mark a task complete until the full unit and full E2E suites pass.
- If the E2E environment is unavailable, keep the task active and report the
  missing gate explicitly.

## Anti-Patterns
- Guessing framework behavior.
- Mixing unrelated web patterns into FastAPI code.
- Shipping endpoints without explicit response/error shape.
