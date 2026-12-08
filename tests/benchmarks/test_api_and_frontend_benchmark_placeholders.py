"""Section 10.2-10.6 benchmark placeholders.

Heavy load, real database, live provider, browser, and agent benchmarks require
external infrastructure and are intentionally gated by environment variables.
"""

import os
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.benchmark
def test_B_API_001_health_endpoint_benchmark_requires_server(benchmark):
    if not os.getenv("E2E_BASE_URL"):
        pytest.skip("Set E2E_BASE_URL for API load benchmark")


@pytest.mark.benchmark
def test_B_API_003_008_voice_and_session_load_require_server(benchmark):
    if not os.getenv("E2E_BASE_URL"):
        pytest.skip("Set E2E_BASE_URL for session/voice load benchmark")


@pytest.mark.benchmark
def test_B_DB_001_012_database_benchmarks_require_test_database():
    if not os.getenv("TEST_DATABASE_URL"):
        pytest.skip("Set TEST_DATABASE_URL for disposable database benchmarks")


@pytest.mark.benchmark
def test_B_FE_001_010_frontend_benchmarks_require_browser_metrics():
    if not os.getenv("E2E_BASE_URL"):
        pytest.skip("Set E2E_BASE_URL for browser performance benchmarks")


@pytest.mark.benchmark
def test_B_AGENT_001_010_agent_benchmarks_require_vertex_test_resource():
    if not os.getenv("VERTEX_AI_AGENT_ID"):
        pytest.skip("Set VERTEX_AI_AGENT_ID for disposable Vertex agent benchmark")


@pytest.mark.benchmark
def test_B_Q_001_010_quality_benchmarks_require_eval_dataset_and_judge():
    if not (ROOT / "oprina" / "eval" / "data" / "test_config.json").exists():
        pytest.skip("Evaluation dataset unavailable")
