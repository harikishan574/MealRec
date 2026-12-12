import os
import tempfile
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


_test_database_directory = tempfile.TemporaryDirectory(prefix="mealrec-tests-")
os.environ["MEALREC_DATABASE_PATH"] = str(
    Path(_test_database_directory.name) / f"{uuid.uuid4().hex}.sqlite3"
)

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
