# Testing Requirements and Placeholder Information

This suite uses fake/mocked values by default. The following external resources are required only for live contract, browser OAuth, and benchmark jobs.

## Required for live contract tests

- Disposable Supabase project URL.
- Disposable Supabase anon key.
- Disposable Supabase service-role key, stored only in CI secrets.
- Disposable Supabase test user and test JWT.
- Google Cloud test project.
- Vertex AI deployed test reasoning-engine resource ID.
- Google OAuth test client ID and secret.
- Gmail test account and refresh token.
- Calendar test account and refresh token.
- Google Speech-to-Text test credentials.
- Google Text-to-Speech test credentials.
- HeyGen test API key and disposable avatar ID.
- Resend test/sandbox API key and verified sender domain.

## Required for browser OAuth tests

- OAuth redirect URI for local or Playwright test host.
- Google OAuth test users allowlisted in consent configuration.
- Test Supabase site URL and redirect URLs.
- Browser test account with email confirmed and password reset access.

## Required for database migration tests

- A disposable PostgreSQL/Supabase instance.
- Permission to create extensions and triggers.
- Permission to execute migrations and RPC functions.
- A cleanup mechanism for all test-created users and contact submissions.

## Placeholder values included in code

- Fake Supabase UUIDs.
- Fake HeyGen session IDs.
- Fake bearer/JWT values.
- Fake Gmail and Calendar message/event IDs.
- Fake Google STT/TTS and provider responses.
- Fake Resend, HeyGen, and Supabase HTTP endpoints.
- Fake test emails in `example.com` domains.

## Known implementation gaps that need decisions or fixes

- Resolve the avatar quota conflict: implementation is 900 seconds/15 minutes while health/UI/error text says 20 minutes.
- Decide whether OAuth callback state must be persisted and replay-protected.
- Decide whether session deletion is soft (`deleted`) or physical cascade.
- Decide whether voice uploads support typed chat or only `/voice/message`.
- Decide whether `/avatar/admin/cleanup` is user-authorized or administrator-only.
- Decide whether local Express HeyGen token server remains supported or FastAPI is canonical.
- Decide whether Supabase contact migration is used by `contact-form` Edge Function.
- Provide a canonical Docker/Cloud Run health environment name for `SUPABASE_KEY`; the backend currently checks `SUPABASE_KEY` while configuration defines `SUPABASE_ANON_KEY` and `SUPABASE_SERVICE_KEY`.
- Replace the missing `app/models/database/token.py` import expected by `TokenRepository` before token-repository live tests can run.
- Verify the exact Vertex SDK event response shape used in production.
- Add a real frontend test configuration and browser binaries for Playwright.

## Execution modes

- Normal CI: unit, mocked integration, security, resilience, migrations with disposable database, frontend component tests.
- Scheduled/manual: live external contract tests.
- Nightly: benchmark/load and browser suites.
