"""Minimal test suite for the StudySync assignment."""

import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../backend"))

from database import SessionLocal, init_db
from main import app
from models import Document, User

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    db = SessionLocal()
    db.query(Document).delete()
    db.query(User).delete()
    db.commit()
    db.close()
    yield
    db = SessionLocal()
    db.query(Document).delete()
    db.query(User).delete()
    db.commit()
    db.close()


def test_student_id_header_present():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers["x-student-id"] == "BSCS23157"


def test_optimistic_locking_prevents_lost_update():
    user_response = client.post(
        "/api/users/",
        json={"clerk_id": "user-1", "email": "user1@example.com"},
    )
    assert user_response.status_code == 200
    user_id = user_response.json()["id"]

    doc_response = client.post(
        "/api/documents/",
        params={"owner_id": user_id},
        json={"title": "Shared Doc", "content": "Original content"},
    )
    assert doc_response.status_code == 200
    doc_id = doc_response.json()["id"]

    first_get = client.get(f"/api/documents/{doc_id}")
    assert first_get.status_code == 200
    version = first_get.json()["version"]

    first_update = client.put(
        f"/api/documents/{doc_id}",
        json={"content": "User 1 edit", "version": version},
    )
    assert first_update.status_code == 200

    conflict_update = client.put(
        f"/api/documents/{doc_id}",
        json={"content": "User 2 edit", "version": version},
    )
    assert conflict_update.status_code == 409
    assert "Conflict" in conflict_update.json()["detail"]
