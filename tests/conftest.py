import pytest


@pytest.fixture(autouse=True)
def _no_real_pulled_mark(monkeypatch, tmp_path):
    """A cord really pulled on this box must not fail the tests, and a test must never leave the real mark."""
    from shop import stop

    monkeypatch.setattr(stop, "MARK", tmp_path / "shop-state" / "stopped")


@pytest.fixture(autouse=True)
def _no_real_vent(monkeypatch):
    """No test switches the workshop's real exhaust fan."""
    from shop import vent

    def refuse(path, body=None):
        raise OSError("tests never reach Home Assistant")

    monkeypatch.setattr(vent, "ha", refuse)
