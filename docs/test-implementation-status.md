# Test Implementation Status

This document records the executable test-harness implementation and items that still require real external resources or product decisions.

## Implemented executable suites

- Section 3.1 configuration unit tests: environment-file selection, production mode, defaults, CORS origins, OAuth flags, derived URLs, missing credentials, invalid numeric values, settings singleton behavior, extra settings, and public-secret exposure.
- Python configuration and encryption unit tests.
- Pydantic request-model validation tests.
- Shared agent utility unit tests.
- Avatar, STT, and TTS unit tests.
- Gmail and Calendar agent/tool unit tests.
- Repository behavior tests with fake Supabase-style clients.
- FastAPI health, route, OpenAPI, and negative API tests.
- Security-negative tests.
- Provider resilience tests.
- pytest-benchmark microbenchmarks.
- Frontend Vitest/Testing Library scaffold and Playwright scaffold.
- Live external-contract test template.
- CI workflow scaffold.
- Section 3.2 unit tests: HTTP exception handling, CORS behavior, root/ping/OpenAPI contracts, startup/shutdown contracts, Supabase and legacy JWT authentication, profile extraction, optional authentication, inactive-user rejection, and sensitive-data masking.
- Section 3.3 unit tests: all 20 `U-USER-REPO-*` cases, including create/get/update/delete, duplicate email, deactivation, password hash, preferences, profile preservation, pagination, serialization, provider failures, and concurrent-update behavior.
- Section 3.6 unit tests: all 22 `U-SESS-REPO-*` cases, covering creation, ownership, filtering, ordering, links, titles, ending, soft deletion, and concurrent updates.
- Section 3.7 unit tests: all 20 `U-MSG-REPO-*` cases, covering text/voice creation, validation, indexes, retrieval, filtering, counts, metadata, ownership, Unicode, and concurrency.
- Section 3.8 unit tests: avatar quota boundary, session lifecycle, duplicate IDs, default avatar, end/missing/error/status contracts, and cross-owner session intent.
- Section 3.9 unit tests: Gmail/Calendar/login/signup authorization URLs, state parsing, disconnect behavior, connection status, expiry, invalid services, and redirect/state contracts.
- Remainder of Section 3 unit tests: added focused AgentService/Vertex, speech/voice, background-token, expanded Gmail/Calendar, cross-agent workflow, frontend utility/component, and Supabase Edge Function unit/source-contract coverage.
- Section 4.1-4.7 integration tests: health/auth/user/session/voice/OAuth/avatar API behavior with fake services and dependency overrides.
- Section 4.8 integration tests: SQL migration schema, trigger/function, quota, OAuth, contact, and cascade contracts.
- Section 4.9-4.16 integration tests: frontend/API boundaries, voice pipeline, Vertex delegation, Gmail/Calendar tools, OAuth/token refresh, HeyGen/avatar lifecycle, and Supabase Edge Function source contracts.
- Section 5 end-to-end tests: Playwright public/auth routes, protected routes, password flows, dashboard session/voice/avatar lifecycle, OAuth settings, profile/account deletion, support/contact, responsive viewports, browser back/forward, and offline/double-send contracts. Live credentials are gated by environment variables.
- Section 6 security tests: JWT algorithms/expiry, ownership and cross-user denial, OAuth replay/open redirect/input checks, XSS/header/SQL/path/prompt-injection contracts, secret exposure, destructive-action confirmation, container/debug endpoint, dependency-lock, and environment-example checks.
- Section 7 resilience tests: Supabase/Vertex/STT/TTS/Gmail/Calendar/HeyGen/Resend outages, database/agent timeouts, retries, token-refresh failures, scheduler exceptions, browser reconnect/refresh, partial OAuth/session/voice/account operations.
- Section 8 migration/schema tests: all 20 `MIG-*` cases, covering clean/repeated migration order, UUID setup, cascade deletes, timestamps, message indexing/activity, quota/avatar functions, OAuth expiry/cleanup, contact case tracking, and health/schema validation.
- Section 9 accessibility/cross-browser tests: Axe Playwright audits, keyboard route/control contracts, voice/sidebar accessibility, conversation screen-reader text, public/auth/settings/support audits, Chromium/Edge/Firefox/WebKit placeholders, and mobile responsive projects.
- Section 10 benchmark tests: executable local benchmarks for settings/JWT/profile/repository/nested/avatar/error structures, plus environment-gated placeholders for API load, disposable database, frontend metrics, Vertex agent, and evaluation-quality benchmarks.

## Not possible from local fake data alone

- Live Supabase auth and database behavior.
- Live Google OAuth callback and token exchange.
- Live Gmail and Calendar provider operations.
- Live Vertex reasoning-engine event behavior.
- Live STT/TTS audio quality.
- Live HeyGen session behavior.
- Live Resend delivery.
- Real browser microphone permission across browsers.

Use the documented disposable environments and fake providers before running these test classes.
