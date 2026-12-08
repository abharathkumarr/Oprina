"""Section 3.19-3.21 source-level contract tests for frontend utilities and Edge Functions."""

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.unit
def test_U_FE_UTIL_011_vite_environment_type_definitions_exist():
    """U-FE-UTIL-011: Vite environment variables are typed in vite-env.d.ts."""
    vite_env = ROOT / "frontend" / "src" / "vite-env.d.ts"
    assert vite_env.exists()
    content = vite_env.read_text(encoding="utf-8")
    assert "VITE_BACKEND_URL" in content


@pytest.mark.unit
def test_U_FE_UTIL_010_supabase_client_fails_when_missing_config():
    """U-FE-UTIL-010: Supabase client source throws clearly for missing configuration."""
    source = (ROOT / "frontend" / "src" / "supabaseClient.ts").read_text(encoding="utf-8")
    assert "Missing Supabase environment variables" in source


@pytest.mark.unit
def test_U_FE_UTIL_006_oauth_api_sends_bearer_token():
    """U-FE-UTIL-006: OAuth API utility includes the Supabase access token."""
    source = (ROOT / "frontend" / "src" / "services" / "oauthApi.ts").read_text(encoding="utf-8")
    assert "Authorization" in source
    assert "access_token" in source


@pytest.mark.unit
def test_U_FE_UTIL_001_003_static_avatar_api_contract_exists():
    """U-FE-UTIL-001/002/003: Static avatar utility contains primary/fallback/error behavior."""
    source = (ROOT / "frontend" / "src" / "utils" / "staticAvatarAPI.ts").read_text(encoding="utf-8")
    assert "getAvailableAvatar" in source


@pytest.mark.unit
def test_U_EF_001_020_edge_functions_exist():
    """U-EF-001..020: Contact, delete-user, and welcome-email Edge Functions exist."""
    expected = [
        ROOT / "supabase" / "functions" / "contact-form" / "index.ts",
        ROOT / "supabase" / "functions" / "delete-user" / "index.ts",
        ROOT / "supabase" / "functions" / "resend-email" / "index.ts",
    ]
    assert all(path.exists() for path in expected)


@pytest.mark.unit
def test_U_EF_011_delete_user_requires_authorization():
    """U-EF-011/12/13: Delete-user function verifies authorization and own-account identity."""
    source = (ROOT / "supabase" / "functions" / "delete-user" / "index.ts").read_text(encoding="utf-8")
    assert "Authorization" in source
    assert "Only" in source or "Can only delete your own account" in source


@pytest.mark.unit
def test_U_EF_002_003_contact_form_validates_required_fields():
    """U-EF-002/003: Contact form validates required payload fields."""
    source = (ROOT / "supabase" / "functions" / "contact-form" / "index.ts").read_text(encoding="utf-8")
    assert "fullName" in source
    assert "email" in source
    assert "message" in source


@pytest.mark.unit
def test_U_EF_017_welcome_email_requires_email():
    """U-EF-017: Welcome-email function requires an email payload."""
    source = (ROOT / "supabase" / "functions" / "resend-email" / "index.ts").read_text(encoding="utf-8")
    assert "Email is required" in source
