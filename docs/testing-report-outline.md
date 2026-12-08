# Formal Conference-Style Report Outline: Testing Systems and Coverage for Oprina

**Proposed title:** *A Layered Testing and Benchmarking Framework for a Multimodal AI Assistant Integrating Conversational Agents, Voice Services, OAuth, and Avatar Streaming*

**Target venue style:** IEEE/ACM software engineering conference or systems evaluation track

**Document status:** Research/report outline

**Working date:** 2026-11-30

---

## 1. Abstract

### 1.1 Purpose

- Summarize the motivation for validating Oprina across frontend, backend, database, agent, external-service, and deployment layers.
- Describe the layered testing philosophy: isolate fast logic, verify component contracts, exercise controlled integrations, and reserve live credentials for scheduled acceptance tests.
- State that the test program combines unit, API, integration, browser, security, resilience, migration, accessibility, and benchmark testing.

### 1.2 Methodology Summary

- Mock external providers while testing local orchestration logic.
- Use disposable credentials and test accounts for live provider contracts.
- Use dependency injection and fake repositories/services to isolate FastAPI endpoints.
- Run browser tests through Playwright and component tests through Vitest/Testing Library.
- Execute Python tests through pytest and pytest-benchmark.

### 1.3 Principal Findings to Report

- Quantitative test counts by level, category, and requirement ID.
- Pass/fail status by suite.
- Critical uncovered or unresolved areas, including live-provider validation and database execution.
- Known implementation risks discovered through test planning or test execution.
- Benchmark baselines and thresholds.

### 1.4 Contributions

- A repeatable test taxonomy for a multimodal, multi-agent application.
- A mock-first testing architecture that protects real Gmail, Calendar, Supabase, Vertex, HeyGen, and Resend resources.
- Negative, security, ownership, and failure-mode coverage designed for voice and external-service workflows.
- A migration and deployment verification strategy aligned with FastAPI, Supabase, Vertex AI, and React/Vite.

---

## 2. Keywords

- Software testing
- Conversational AI
- Agent systems
- Voice interfaces
- OAuth security
- Supabase
- FastAPI
- Google Vertex AI
- React testing
- Playwright
- Vitest
- pytest
- Benchmarking
- Resilience engineering
- Web accessibility

---

## 3. Introduction

### 3.1 Research Problem

- Oprina combines heterogeneous technologies with asynchronous and external dependencies.
- Failures may occur in user identity, data persistence, agent routing, provider APIs, voice conversion, browser recording, avatar streaming, or quota enforcement.
- Traditional unit testing alone cannot validate end-to-end behavior across this system boundary.

### 3.2 Testing Challenges

- External provider nondeterminism.
- Real account and credential risk.
- Long-running voice and streaming sessions.
- Cross-user ownership and sensitive OAuth token handling.
- Agent event-shape variability.
- Partial-failure behavior across STT, LLM, TTS, database, and provider layers.
- Browser and microphone permission differences.
- Schema and migration dependencies.
- The conflict between 15-minute implementation quota and 20-minute documentation text.

### 3.3 Research Questions

- RQ1: How can a layered test architecture validate a multimodal assistant while isolating external providers?
- RQ2: What testing framework combination gives the highest useful coverage for React, FastAPI, ADK, Supabase, and Vertex AI components?
- RQ3: How can ownership, OAuth, and destructive-operation security be tested before production deployment?
- RQ4: Which failure modes require mock-based recovery tests rather than live-provider tests?
- RQ5: Which metrics accurately represent agent, voice, API, database, and frontend performance?

### 3.4 Scope and Non-Scope

- In scope: unit, component, API, integration, browser, security, resilience, migration, accessibility, and benchmark tests.
- Non-scope: open-ended model quality evaluation without reproducible scenarios.
- Non-scope: destructive testing against production Gmail, Calendar, Supabase, HeyGen, or Resend accounts.
- Non-scope: external provider availability guarantees.

---

## 4. System Under Test

### 4.1 Functional Overview

- React/TypeScript frontend.
- FastAPI backend.
- Supabase authentication and PostgreSQL storage.
- Google ADK root, email, and calendar agents.
- Vertex AI Agent Engine deployment.
- Google Speech-to-Text and Text-to-Speech.
- Gmail and Google Calendar APIs.
- HeyGen streaming avatars and static fallback.
- Supabase Edge Functions and Resend notifications.

### 4.2 Major Runtime Flow

```text
Browser/React
  -> Supabase JWT and Auth
  -> FastAPI API
  -> Vertex AI ADK Agent
  -> Gmail or Calendar sub-agent
  -> External provider
  <- Text or tool result
  <- STT/TTS processing
  <- Supabase persistence
  -> React conversation and avatar UI
```

### 4.3 Testing Boundaries

- Browser boundary.
- HTTP/API boundary.
- Authentication boundary.
- Repository/database boundary.
- Speech boundary.
- Vertex/ADK boundary.
- Gmail/Calendar OAuth boundary.
- HeyGen boundary.
- Resend/Edge Function boundary.
- Container/deployment boundary.

---

## 5. Testing Philosophy

### 5.1 Mock-First Principle

- Unit tests mock third-party services and repository implementations.
- Mock-first tests should be deterministic, fast, secret-free, and repeatable.
- Every mock should model both success and negative/provider-failure behavior.

### 5.2 Contract-Based Testing Principle

- Test stable response shapes, error codes, status codes, and ownership rules.
- Capture provider event shapes and migration constraints.
- Treat external provider contracts as versioned interfaces rather than implementation assumptions.

### 5.3 Risk-Based Testing Principle

- Prioritize security-critical and destructive behavior.
- Prioritize session ownership and account isolation.
- Prioritize OAuth token safety and exact avatar quota behavior.
- Prioritize voice workflow stage failures and partial persistence.

### 5.4 Negative-First Security Principle

- Every protected operation should have unauthenticated, expired-token, wrong-owner, malformed-input, and replay tests.
- Every destructive operation should have confirmation and cancellation tests.
- Every external provider call should have timeout, permission, outage, and invalid-response tests.

### 5.5 Live-Contract Separation Principle

- Normal CI excludes live provider tests.
- Live tests require disposable tenants, accounts, projects, and credentials.
- Live tests validate real provider behavior but are not substitutes for deterministic mocks.
- Live test cleanup must be automatic and verified.

### 5.6 Evidence-Based Verification Principle

- Tests assert observable behavior rather than implementation preferences.
- Failure reports include exact status, response shape, rule, or provider event.
- Benchmark reports include baseline, variance, percentiles, and resource measurements.

---

## 6. Test Frameworks and Tooling

### 6.1 Python pytest

**Role:** Core Python test runner.

**Used for:**

- Backend unit tests.
- FastAPI integration tests.
- Repository tests.
- Agent tool tests.
- Security negative tests.
- Resilience tests.
- Migration source-contract tests.
- Benchmark orchestration.

**Relevant configuration:**

- `pytest.ini`.
- Async support through pytest-asyncio.
- Strict markers for unit, integration, security, resilience, benchmark, and live test categories.
- Shared fixtures in `tests/conftest.py`.

### 6.2 pytest-benchmark

**Role:** Microbenchmark and local performance measurement.

**Used for:**

- Encryption round trips.
- JWT validation.
- Settings lookup.
- Profile mapping.
- Repository fake-operation timing.
- Nested lookup and text processing.

**Report metrics:**

- Median.
- Mean.
- Minimum/maximum.
- Standard deviation.
- Rounds and iterations.

### 6.3 FastAPI TestClient

**Role:** In-process HTTP integration testing.

**Used for:**

- Endpoint status codes.
- Pydantic response models.
- Dependency overrides.
- Authentication-negative behavior.
- Router and OpenAPI inventory.
- Multipart voice request structure.
- OAuth/avatar/session route contracts.

### 6.4 Pydantic

**Role:** Request and response schema validation.

**Used for:**

- Title, voice, audio, avatar, user, and OAuth payload constraints.
- Format normalization.
- Negative validation.
- Response-model consistency.

### 6.5 unittest.mock

**Role:** Local Python provider/repository mocking.

**Used for:**

- Gmail/Calendar service clients.
- Vertex response clients.
- STT/TTS clients.
- Repository data access.
- Background-token refresh behavior.

### 6.6 Vitest

**Role:** Frontend unit test runner.

**Used for:**

- Protected routes.
- Conversation display.
- Utility and component behavior.
- Fast local React state tests.

### 6.7 React Testing Library

**Role:** Component behavior verification.

**Used for:**

- Rendered UI states.
- User-visible text.
- Callback behavior.
- Loading, empty, error, success, and responsive-state assertions.

### 6.8 jsdom

**Role:** Browser-like DOM environment for component tests.

**Used for:**

- Route rendering.
- DOM matchers.
- Component event behavior.
- Scroll and media compatibility placeholders.

### 6.9 Mock Service Worker

**Role:** HTTP interception for frontend integration tests.

**Recommended use:**

- Mock FastAPI responses.
- Mock Supabase Edge Function responses.
- Simulate network outages and slow responses.
- Isolate frontend tests from real provider credentials.

### 6.10 Playwright

**Role:** Real-browser end-to-end and visual behavior testing.

**Used for:**

- Authentication journeys.
- Protected routing.
- Password reset.
- Public contact form.
- Session UI.
- Microphone permission behavior.
- Avatar mode switching.
- Responsive layouts.
- Browser back/forward and offline recovery.

### 6.11 Axe Core through Playwright

**Role:** Automated accessibility auditing.

**Used for:**

- Serious/critical WCAG rule violations.
- Labels and form controls.
- Page structure.
- Contrast and landmark checks where supported.

### 6.12 Google ADK AgentEvaluator

**Role:** Agent workflow evaluation.

**Used for:**

- Email workflow data.
- Calendar workflow data.
- Cross-agent workflow data.
- Multi-run evaluation and pass-rate measurement.

### 6.13 Supabase and SQL Migration Contracts

**Role:** Database and schema verification.

**Used for:**

- Migration ordering.
- Trigger/function contracts.
- Cascade behavior.
- OAuth token expiry cleanup.
- Avatar quota constraints.
- Contact migration.

### 6.14 Discretionary Load Tools

**Recommended external tools:**

- k6 or Locust for API load.
- Lighthouse or Web Vitals tooling for frontend performance.
- PostgreSQL EXPLAIN/query plans for database benchmarks.
- Profiling artifacts for agent and voice latency.

---

## 7. Test Taxonomy and Traceability

### 7.1 Unit Test Categories

- Section 3.1: configuration and startup.
- Section 3.2–3.4: application, authentication, and encryption.
- Section 3.5–3.8: repositories and avatar services.
- Section 3.9: OAuth service.
- Section 3.10–3.14: agent, Vertex, voice, STT/TTS, and background token services.
- Section 3.15–3.18: Gmail, Calendar, shared utilities, and workflows.
- Section 3.19–3.21: frontend utilities/components and Edge Functions.

### 7.2 Integration Categories

- Health and diagnostics.
- Auth and user APIs.
- Session and message APIs.
- Voice API.
- OAuth and avatar APIs.
- Supabase migrations.
- Frontend/API boundaries.
- Voice pipeline.
- Vertex and provider boundaries.
- Edge Functions.

### 7.3 End-to-End Categories

- Public pages.
- Signup/login/password recovery.
- Protected routes.
- Conversation/session lifecycle.
- Microphone and voice playback.
- Avatar modes and quota.
- Settings and OAuth.
- Account deletion and contact forms.
- Browser responsiveness and offline behavior.

### 7.4 Security Categories

- Authentication algorithm and expiry.
- Cross-user ownership.
- OAuth replay and redirects.
- Injection and XSS.
- Secret exposure.
- Header and multipart validation.
- Rate limits and replay.
- Prompt and destructive-action policies.
- Container/debug exposure.

### 7.5 Resilience Categories

- Provider outages.
- Database and agent timeouts.
- Partial callback/storage operations.
- Browser refresh and network loss.
- Duplicate retries and idempotency.
- Token refresh failures.
- Account deletion partial failure.

### 7.6 Migration Categories

- Clean migration.
- Duplicate migration.
- Foreign-key/cascade behavior.
- Trigger behavior.
- SQL function behavior.
- Contact migration.
- Schema health.

### 7.7 Traceability Matrix Structure

The report should include a matrix with columns:

- Test ID.
- Test category.
- Component.
- Requirement/risk.
- Framework.
- Execution environment.
- External dependency.
- Success count.
- Failure count.
- Skip reason.
- Automation status.
- Owner.
- Release gate.

---

## 8. Test Environment and Test Data

### 8.1 Local Mock Environment

- No live credentials required.
- Fake UUIDs and session IDs.
- In-memory repositories.
- Mock STT/TTS/Vertex/Gmail/Calendar/HeyGen/Resend clients.
- Fixed timestamps and deterministic random values.

### 8.2 Disposable Integration Environment

- Disposable Supabase project.
- Test Supabase users and JWTs.
- Disposable Google Cloud project.
- Test Vertex resource.
- Test Gmail and Calendar accounts.
- Test HeyGen workspace/account.
- Resend sandbox configuration.

### 8.3 Test Data Management

- Generate unique IDs per run.
- Use example.com or explicitly reserved test addresses.
- Clean users and all dependent data after tests.
- Never store plaintext OAuth or service credentials in fixtures.
- Record provider state changes for rollback/verification.

### 8.4 Environment Variables

- `TEST_DATABASE_URL`.
- `E2E_BASE_URL`.
- `E2E_LIVE_AUTH`.
- `E2E_TEST_EMAIL` / `E2E_TEST_PASSWORD`.
- `E2E_RESET_URL`.
- `E2E_TEST_AUDIO`.
- `E2E_DISPOSABLE_ACCOUNT`.
- `VERTEX_AI_AGENT_ID`.
- Provider and OAuth test credentials held in CI secrets.

---

## 9. Coverage Strategy

### 9.1 Line and Branch Coverage

- Backend core services: target 85% line / 90% branch coverage for critical authentication, session, voice, OAuth, and avatar logic.
- Agent tools: target 80% line coverage.
- Frontend critical state: target 80% component logic coverage.
- Protected routes/account deletion: target 100% of authorization decisions.

### 9.2 Route Coverage

- Every HTTP route has at least one success test or one justified live/contract test.
- Every protected route has missing-token and malformed-token tests.
- Every destructive route has wrong-owner and duplicate/replay tests.

### 9.3 Data and Migration Coverage

- Every migration file is exercised in a clean disposable database.
- Every trigger and RPC has a behavior test.
- Every foreign-key cascade is verified.
- Constraints are tested through valid and invalid input.

### 9.4 Agent Coverage

- Root direct-answer scenarios.
- Email sub-agent routing.
- Calendar sub-agent routing.
- Cross-agent workflows.
- Confirmation behavior.
- Positional reference resolution.
- Token/credential failure behavior.

### 9.5 Frontend Coverage

- Public, authentication, protected, settings, support, and dashboard routes.
- Loading, empty, error, success, and processing states.
- Avatar switching and quota exhaustion.
- Microphone permission and recording states.
- Responsive viewport behavior.

### 9.6 Coverage Interpretation

- Coverage is one quality indicator, not the primary success criterion.
- Security and ownership are validated through scenario coverage.
- Provider contracts and quality require live or evaluation evidence.
- Benchmarks require baselines and repeated runs.

---

## 10. Experimental and Benchmark Methodology

### 10.1 Benchmark Classes

- Backend microbenchmarks.
- API load benchmarks.
- Database benchmarks.
- Frontend performance benchmarks.
- Agent benchmarks.
- Agent-quality benchmarks.

### 10.2 Backend Microbenchmark Metrics

- Settings initialization.
- JWT validation.
- Encryption/decryption.
- Profile mapping.
- Repository lookup/insert timing.
- Nested workflow lookup.
- Avatar quota lookup.
- Exception payload construction.

### 10.3 API Load Metrics

- Requests per second.
- Median/p95/p99 latency.
- Error rate.
- Queue time.
- Memory and CPU.
- Connection reuse.
- Cold and warm start behavior.

### 10.4 Database Metrics

- User lookup.
- Session list.
- Message history.
- Active avatar sessions.
- Quota updates.
- Concurrent inserts and title updates.
- Migration time.
- Cascade delete cost.

### 10.5 Voice and Agent Metrics

- STT latency.
- Agent time-to-first-event.
- Agent completion latency.
- TTS latency.
- Response length and token usage.
- Tool-routing success.
- Confirmation compliance.
- Cross-agent accuracy.

### 10.6 Frontend Metrics

- First contentful paint.
- Time to interactive.
- Route-load latency.
- Session-switch latency.
- Message render cost at 100/1,000 entries.
- Static-avatar load/cache behavior.
- HeyGen stream-ready latency.
- Audio playback startup.

### 10.7 Benchmark Reproducibility

- Pin dependency versions for benchmark runs.
- Record machine architecture and runtime versions.
- Run a fixed warm-up phase.
- Execute repeated rounds.
- Archive raw samples and summary statistics.
- Compare against rolling baselines.
- Mark provider-dependent benchmarks separately.

---

## 11. CI/CD and Release Integration

### 11.1 Pull Request Unit Job

- Python unit tests.
- Frontend Vitest/Testing Library.
- Migration source-contract tests.
- Lint and type checks.
- Secret/dependency scans.
- Fast local runtime target: under 10 minutes.

### 11.2 Integration Job

- Mocked FastAPI integration.
- Disposable database migration tests.
- OAuth contract tests.
- Agent tool tests.
- Edge Function unit tests.
- OpenAPI schema snapshots.

### 11.3 Browser Job

- Public smoke tests.
- Critical authenticated flows with disposable accounts.
- Chromium desktop.
- Firefox/WebKit only where explicitly supported.
- Mobile viewport smoke tests.

### 11.4 Live Contract Job

- Vertex session and message smoke tests.
- STT/TTS test audio.
- Gmail and Calendar disposable account operations.
- HeyGen token/session lifecycle.
- Resend sandbox delivery.

### 11.5 Benchmark Job

- Nightly microbenchmark suite.
- API load job.
- Database benchmark job.
- Frontend performance job.
- Agent evaluation dataset.
- Historical trend artifact.

### 11.6 Release Gates

- All P0 tests pass.
- No critical/high dependency findings.
- No secret leakage findings.
- Clean migration on a disposable database.
- Protected routes and ownership decisions pass.
- Critical Playwright journeys pass.
- Quota contract aligned across code, database, UI, and docs.
- No severe benchmark regression.

---

## 12. Known Limitations and Validity Threats

### 12.1 Live Provider Nondeterminism

- Gmail/Calendar/Vertex/HeyGen/Resend behavior can vary.
- Live tests require explicit cleanup and retry limits.

### 12.2 Agent Quality Variability

- Model output is probabilistic.
- Accuracy requires repeated AgentEvaluator runs and scenario baselines.
- Human ratings may be necessary for ambiguous quality dimensions.

### 12.3 Browser Compatibility

- MediaRecorder/WebM support varies by browser.
- HeyGen streaming behavior may differ across engines.
- Microphone permissions are environment-dependent.

### 12.4 Mock Fidelity

- Mocks may not reproduce provider event timing or malformed payloads.
- Contract tests and live smoke tests must supplement mocks.

### 12.5 Schema Divergence

- Backend and Supabase migrations are not managed by one visible migration system.
- Test database setup must verify migration order and reapplication behavior.

### 12.6 Quota Conflict

- 900-second implementation differs from 20-minute references in documentation/UI.
- Release should establish one canonical quota before benchmark and acceptance tests are trusted.

### 12.7 Missing External Credentials

- Live tests remain intentionally skipped or gated.
- Required credentials and data are listed in `tests/TESTING_REQUIREMENTS.md`.

---

## 13. Results Section Template

### 13.1 Test Inventory Results

- Number of unit tests.
- Number of integration tests.
- Number of browser tests.
- Number of security tests.
- Number of resilience tests.
- Number of migration tests.
- Number of benchmark tests.
- Number of live-contract tests.

### 13.2 Pass/Skip/Fail Table

- Suite name.
- Environment.
- Pass count.
- Skip count.
- Failure count.
- Duration.
- External dependency.

### 13.3 Coverage Results

- Python line/branch coverage.
- Route coverage.
- Repository coverage.
- Migration coverage.
- Frontend component coverage.
- Security scenario coverage.

### 13.4 Performance Results

- Baseline table.
- Current run table.
- Percentile charts.
- Regression delta.
- 95/99 percentile latency.

### 13.5 Defect Findings

- Root-cause category.
- Severity.
- Reproducible test ID.
- Component affected.
- Fix status.
- Re-test status.

### 13.6 Release Readiness Conclusion

- P0 test status.
- Live contract status.
- Known risks.
- Approved/rejected deployment recommendation.

---

## 14. Discussion

### 14.1 Benefits of the Proposed Architecture

- Fast deterministic feedback.
- Clear security and ownership validation.
- Safe provider interaction.
- Traceable test IDs.
- Support for local and production environment modes.

### 14.2 Costs and Tradeoffs

- Test-maintenance effort.
- Mock-fidelity cost.
- Live-provider test scheduling.
- Agent quality evaluation complexity.
- Benchmark infrastructure cost.

### 14.3 Lessons Learned

- External providers should be behind explicit service interfaces.
- OAuth and token handling deserve dedicated negative tests.
- Voice needs stage-aware failure reporting.
- Avatar quota and session lifecycle need database plus API plus browser tests.
- Agent state should be checked across turns, not only at final response.

---

## 15. Conclusion

- Restate the testing architecture and principal findings.
- Explain the contribution to Oprina's reliability and verification process.
- State which testing levels are currently implemented and which require live infrastructure.
- Summarize release recommendations.

---

## 16. Reproducibility Appendix

### 16.1 Local Test Commands

```powershell
python -m pytest tests -m "not live and not benchmark" -q
python -m pytest tests/benchmarks -q
python -m pytest tests/live_contract_template.py -m live -q
cd frontend
npx vitest run --config vitest.config.ts src/test
npx playwright test --config=e2e/playwright.config.ts
```

### 16.2 Environment Matrix

- Local mock environment.
- Disposable database environment.
- Disposable Supabase/OAuth environment.
- Vertex test environment.
- Browser test environment.
- Live provider contract environment.

### 16.3 Required Files and Fixtures

- `tests/conftest.py`.
- `tests/TESTING_REQUIREMENTS.md`.
- `tests/README.md`.
- `frontend/vitest.config.ts`.
- `e2e/playwright.config.ts`.
- Migration files.
- Evaluation datasets.

### 16.4 External Information Still Needed

- Disposable credentials.
- Database connection.
- Vertex resource ID.
- Playwright browser binaries.
- Provider test accounts.
- Production thresholds and SLA targets.
- Final canonical avatar quota value.

---

## 17. References and Related Work

- Add citations for:
  - Software testing pyramid and layered test strategies.
  - Property/fuzz testing if Hypothesis is adopted.
  - Contract testing principles.
  - OAuth 2.0 security practices.
  - Web accessibility standards (WCAG).
  - Google ADK and Vertex AI Agent Engine documentation.
  - Supabase Auth/PostgreSQL documentation.
  - HeyGen streaming avatar SDK documentation.
  - FastAPI, React, Playwright, Vitest, pytest, and pytest-benchmark documentation.
