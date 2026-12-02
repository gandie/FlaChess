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
- Before completion, call the shared CI stages:
  `.\venv\Scripts\python.exe .\tools\run_ci.py frontend`,
  `.\venv\Scripts\python.exe .\tools\run_ci.py unit`, and
  `.\venv\Scripts\python.exe .\tools\run_ci.py e2e`.
- Direct focused checks are useful during development but do not replace those
  completion gates.
- If the E2E environment is unavailable, keep the task active and report the
  missing gate explicitly.

## Anti-Patterns
- Guessing framework behavior.
- Mixing unrelated web patterns into FastAPI code.
- Shipping endpoints without explicit response/error shape.
