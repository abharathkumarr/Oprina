# EXTERNAL-LIVE-CONTRACT TEST TEMPLATE
# Do not run without disposable test credentials.

import os
import pytest

pytestmark = [pytest.mark.live, pytest.mark.slow]


@pytest.mark.live
def test_vertex_resource_is_configured():
    assert os.getenv("VERTEX_AI_AGENT_ID"), "Missing fake/real test Vertex resource ID"


@pytest.mark.live
def test_supabase_test_project_is_configured():
    assert os.getenv("SUPABASE_URL"), "Missing disposable Supabase URL"
    assert os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_ANON_KEY")


@pytest.mark.live
def test_google_test_project_is_configured():
    assert os.getenv("GOOGLE_CLOUD_PROJECT"), "Missing disposable Google Cloud project"


@pytest.mark.live
def test_heygen_test_credentials_are_configured():
    assert os.getenv("HEYGEN_API_KEY"), "Missing disposable HeyGen API key"
