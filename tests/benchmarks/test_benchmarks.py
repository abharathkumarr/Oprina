import pytest

from app.utils.encryption import EncryptionManager
from oprina.common.utils import safe_get_nested_value, truncate_string


@pytest.mark.benchmark
def test_benchmark_encryption_round_trip(benchmark):
    key = EncryptionManager.generate_key()
    manager = EncryptionManager(key)

    def round_trip():
        ciphertext = manager.encrypt("benchmark-token")
        return manager.decrypt(ciphertext)

    assert benchmark(round_trip) == "benchmark-token"


@pytest.mark.benchmark
def test_benchmark_nested_lookup(benchmark):
    data = {"level1": {"level2": {"level3": "value"}}}

    def lookup():
        return safe_get_nested_value(data, ["level1", "level2", "level3"])

    assert benchmark(lookup) == "value"


@pytest.mark.benchmark
def test_benchmark_string_truncation(benchmark):
    text = "Oprina benchmark text " * 100
    result = benchmark(truncate_string, text, 200)
    assert len(result) <= 200
