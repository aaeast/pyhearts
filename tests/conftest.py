import pytest
from pydealer import Stack


@pytest.fixture
def deterministic_shuffle(monkeypatch):
    monkeypatch.setattr(Stack, "shuffle", lambda self: self)
