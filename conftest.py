"""Hace que pytest funcione desde cualquier carpeta de trabajo."""
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent


@pytest.fixture(autouse=True)
def _desde_la_raiz(monkeypatch):
    monkeypatch.chdir(RAIZ)
