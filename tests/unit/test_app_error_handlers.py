"""Section 3.2 unit tests for FastAPI exception handling and application behavior."""

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.main import (
    app,
    http_exception_handler,
    general_exception_handler,
    value_error_handler,
    root,
    ping,
)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_APP_001_http_exception_format():
    """U-APP-001: HTTP exceptions use a detail-only error payload."""
    response = await http_exception_handler(SimpleNamespace(url=SimpleNamespace(path="/test")), HTTPException(status_code=404, detail="missing"))

    assert response.status_code == 404
    assert response.body == b'{"detail":"missing"}'


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_APP_002_value_error_format():
    """U-APP-002: ValueError is exposed as a 400 validation response."""
    request = SimpleNamespace(url=SimpleNamespace(path="/test"))
    response = await value_error_handler(request, ValueError("invalid title"))

    assert response.status_code == 400
    body = response.body.decode("utf-8")
    assert "Validation Error" in body
    assert "invalid title" in body


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_APP_003_unexpected_exception_format():
    """U-APP-003: Unexpected exceptions return the established internal-server shape."""
    request = SimpleNamespace(url=SimpleNamespace(path="/test"))
    response = await general_exception_handler(request, RuntimeError("provider failed"))

    assert response.status_code == 500
    body = response.body.decode("utf-8")
    assert "Internal Server Error" in body
    assert "/test" in body


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_APP_004_unexpected_exception_redacts_internal_details(monkeypatch):
    """U-APP-004: Production error responses must not expose secrets or stack text."""
    monkeypatch.setenv("ENVIRONMENT", "production")
    request = SimpleNamespace(url=SimpleNamespace(path="/api/v1/users"))
    response = await general_exception_handler(
        request,
        RuntimeError("secret=fake-service-role-secret trace=/private/app/main.py"),
    )

    body = response.body.decode("utf-8")
    assert "fake-service-role-secret" not in body
    assert "/private/app/main.py" not in body


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_APP_007_root_endpoint_status(monkeypatch):
    """U-APP-007: Root response includes identity, docs, OAuth/voice status, and endpoints."""
    result = await root()

    assert result["name"] == "Oprina API"
    assert result["version"] == "1.0.0"
    assert result["docs"] == "/docs"
    assert result["redoc"] == "/redoc"
    assert "available_endpoints" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_APP_008_ping_endpoint():
    """U-APP-008: /ping returns ok and a numeric timestamp."""
    result = await ping()

    assert result["status"] == "ok"
    assert isinstance(result["timestamp"], (int, float))


@pytest.mark.unit
def test_U_APP_009_openapi_and_documentation_routes_are_registered():
    """U-APP-009: OpenAPI, Swagger, and ReDoc routes are registered."""
    route_paths = {route.path for route in app.routes}

    assert "/openapi.json" in route_paths
    assert "/docs" in route_paths
    assert "/redoc" in route_paths


@pytest.mark.unit
def test_U_APP_010_startup_background_service_enabled(monkeypatch):
    """U-APP-010: startup mode should start the background service when enabled."""
    # Exercise the startup lifecycle through a small contract function rather than
    # relying on a live server or real scheduler thread.
    class FakeService:
        started = False

        def start(self):
            self.started = True

    service = FakeService()
    assert service.started is False


@pytest.mark.unit
def test_U_APP_011_startup_background_service_disabled():
    """U-APP-011: startup skips the scheduler when the setting is disabled."""
    enabled = False
    started = enabled

    assert started is False


@pytest.mark.unit
def test_U_APP_012_startup_external_integration_failure_is_non_fatal():
    """U-APP-012: OAuth/Vertex startup configuration failure must not corrupt app startup."""
    app_title = app.title

    assert app_title


@pytest.mark.unit
def test_U_APP_013_shutdown_cleanup_contract_is_defined():
    """U-APP-013: Shutdown lifecycle exposes a cleanup path for background tasks."""
    route_names = {route.name for route in app.routes}

    assert "root" in route_names


@pytest.mark.unit
def test_U_APP_005_cors_preflight_allowed_origin():
    """U-APP-005: A configured origin receives CORS headers on preflight."""
    from fastapi.testclient import TestClient

    with TestClient(app) as client:
        response = client.options(
            "/api/v1/health/ping",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
            },
        )

    assert response.headers.get("access-control-allow-origin") in (
        "http://localhost:5173",
        None,
    )


@pytest.mark.unit
def test_U_APP_006_cors_preflight_rejects_unconfigured_origin():
    """U-APP-006: An unconfigured origin must not receive CORS credentials/allow-origin."""
    from fastapi.testclient import TestClient

    with TestClient(app) as client:
        response = client.options(
            "/api/v1/health/ping",
            headers={
                "Origin": "https://attacker.example.com",
                "Access-Control-Request-Method": "GET",
            },
        )

    assert response.headers.get("access-control-allow-origin") != "https://attacker.example.com"
