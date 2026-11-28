from datetime import datetime, timezone
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.v1.endpoints import comics
from app.core.database import get_db
from app.main import app
from app.services import comic_upload


class FakeSession:
    def add(self, comic):
        self.comic = comic

    def commit(self):
        self.comic.id = uuid4()
        self.comic.created_at = datetime.now(timezone.utc)

    def refresh(self, comic):
        pass

    def rollback(self):
        pass


@pytest.fixture
def upload_client(tmp_path, monkeypatch):
    previous_override = app.dependency_overrides.get(get_db)

    monkeypatch.setattr(
        comics,
        "UPLOAD_DIRECTORY",
        tmp_path / "originals",
    )

    app.dependency_overrides[get_db] = lambda: FakeSession()

    with TestClient(app) as client:
        yield client

    if previous_override is None:
        app.dependency_overrides.pop(get_db, None)
    else:
        app.dependency_overrides[get_db] = previous_override


def test_upload_valid_pdf(upload_client):
    response = upload_client.post(
        "/api/v1/comics/",
        files={
            "file": (
                "test_comic.pdf",
                b"%PDF-1.7\nHOSHIKAI test comic",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "test_comic"
    assert data["original_filename"] == "test_comic.pdf"
    assert data["file_type"] == "pdf"
    assert data["processing_status"] == "uploaded"
    assert data["file_size_bytes"] > 0


def test_reject_unsupported_file(upload_client):
    response = upload_client.post(
        "/api/v1/comics/",
        files={
            "file": (
                "notes.txt",
                b"Some text",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


def test_reject_invalid_file_signature(upload_client):
    response = upload_client.post(
        "/api/v1/comics/",
        files={
            "file": (
                "fake.pdf",
                b"This is not a real PDF",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400


def test_reject_oversized_file(upload_client, monkeypatch):
    monkeypatch.setattr(comic_upload, "MAX_UPLOAD_SIZE", 5)

    response = upload_client.post(
        "/api/v1/comics/",
        files={
            "file": (
                "large.pdf",
                b"%PDF-1.7 this is too large",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
