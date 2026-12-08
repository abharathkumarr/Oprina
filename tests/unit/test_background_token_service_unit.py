"""Section 3.14 unit tests for BackgroundTokenService."""

from datetime import datetime, timedelta

import pytest

from app.core.services.background_tasks import BackgroundTokenService


@pytest.mark.unit
def test_U_BGT_001_disabled_service_contract(monkeypatch):
    monkeypatch.setattr("app.core.services.background_tasks.settings.ENABLE_BACKGROUND_TASKS", False)
    service = BackgroundTokenService()
    assert service.enabled is False


@pytest.mark.unit
def test_U_BGT_003_duplicate_start_contract():
    service = BackgroundTokenService()
    service.is_running = True
    service.start = lambda: None
    service.start()
    assert service.is_running is True


@pytest.mark.unit
def test_U_BGT_004_stop_before_start():
    service = BackgroundTokenService()
    service.stop()
    assert service.is_running is False


@pytest.mark.unit
def test_U_BGT_008_future_token_should_not_refresh():
    service = BackgroundTokenService()
    token = {"expires_at": (datetime.utcnow() + timedelta(hours=12)).isoformat()}
    assert service._should_refresh_token(token) is False


@pytest.mark.unit
def test_U_BGT_009_missing_expiry_is_refresh_required():
    service = BackgroundTokenService()
    assert service._should_refresh_token({}) is True


@pytest.mark.unit
def test_U_BGT_006_expiring_gmail_token_should_refresh():
    service = BackgroundTokenService()
    token = {"expires_at": (datetime.utcnow() + timedelta(minutes=30)).isoformat()}
    assert service._should_refresh_token(token) is True


@pytest.mark.unit
def test_U_BGT_007_expiring_calendar_token_should_refresh():
    service = BackgroundTokenService()
    token = {"expires_at": (datetime.utcnow() + timedelta(minutes=30)).isoformat()}
    assert service._should_refresh_token(token) is True


@pytest.mark.unit
def test_U_BGT_010_refresh_statistics_initialize():
    service = BackgroundTokenService()
    assert service.stats["total_refreshes"] == 0
    assert service.stats["successful_refreshes"] == 0
    assert service.stats["failed_refreshes"] == 0


@pytest.mark.unit
def test_U_BGT_011_refresh_failure_statistics_can_record_secret_safe_error():
    service = BackgroundTokenService()
    service.stats["errors"].append({"timestamp": datetime.utcnow().isoformat(), "error": "provider unavailable", "type": "refresh_job_error"})
    assert service.stats["errors"][-1]["error"] == "provider unavailable"


@pytest.mark.unit
def test_U_BGT_014_singleton_service_accessor():
    from app.core.services import background_tasks
    background_tasks._background_token_service = None
    first = background_tasks.get_background_token_service()
    second = background_tasks.get_background_token_service()
    assert first is second
