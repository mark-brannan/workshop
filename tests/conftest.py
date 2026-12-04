import pytest


@pytest.fixture(autouse=True)
def _no_real_pulled_mark(monkeypatch, tmp_path):
    """A cord really pulled on this box must not fail the tests, and a test must never leave the real mark."""
    from shop import stop

    monkeypatch.setattr(stop, "MARK", tmp_path / "shop-state" / "stopped")
