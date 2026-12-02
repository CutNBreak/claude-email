import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "email" / "scripts"))
sys.path.insert(0, str(ROOT / "hooks"))


class FakeDNS:
    """lookup(name, rdtype) backed by a dict {(name, rdtype): [records]}."""

    def __init__(self, records):
        self.records = {(n.lower(), t): v for (n, t), v in records.items()}
        self.queries = []

    def __call__(self, name, rdtype):
        self.queries.append((name.lower(), rdtype))
        return list(self.records.get((name.lower(), rdtype), []))


@pytest.fixture
def fake_dns():
    return FakeDNS


@pytest.fixture
def root():
    return ROOT
