# Oprina Test Harness

## Python

Run unit and mocked integration tests:

```powershell
python -m pytest tests -m "not live and not benchmark" -q
```

Run benchmark tests:

```powershell
python -m pytest tests/benchmarks -q
```

Run live contract tests only with disposable credentials:

```powershell
python -m pytest tests/live_contract_template.py -m live -q
```

## Frontend Unit Tests

The standalone Vitest configuration is `frontend/vitest.config.ts`.

```powershell
cd frontend
npx vitest run --config vitest.config.ts src/test
```

## Playwright Tests

The standalone Playwright configuration is `e2e/playwright.config.ts`.

```powershell
npx playwright test --config=e2e/playwright.config.ts
```

## Notes

- Tests use mocks and fake IDs by default.
- Live tests are excluded from normal runs.
- Existing project package and source files remain unchanged.
- See `TESTING_REQUIREMENTS.md` for credentials and unresolved decisions.
