import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

os.environ.setdefault("EVALFORGE_USE_MOCK", "always")

# Keep test state in a throwaway folder so runs never touch data/evalforge.db,
# data/index.json or a database URL from a local .env file.
_TMP = Path(tempfile.mkdtemp(prefix="evalforge-tests-"))
os.environ.setdefault("EVALFORGE_DB_URL", f"sqlite:///{(_TMP / 'evalforge.db').as_posix()}")
os.environ.setdefault("EVALFORGE_INDEX_PATH", str(_TMP / "index.json"))


@pytest.fixture(scope="session")
def client():
    """A TestClient that runs the app's startup hooks.

    Entering TestClient as a context manager runs the lifespan startup, which
    creates the DB schema and builds the KB index. A bare TestClient(app)
    skips it, so /api/compare and friends failed with "no such table".
    """
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c:
        yield c
