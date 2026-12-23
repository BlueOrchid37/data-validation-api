# Run with:  pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def upload(headers):
    with open("sample_data.csv", "rb") as f:
        return client.post("/validate", headers=headers, files={"file": ("a.csv", f)})


def test_login_required():
    assert upload({}).status_code in (401, 403)
    assert upload({"Authorization": "Bearer fake"}).status_code == 401


def test_validate():
    token = client.post("/login", json={"username": "admin", "password": "admin123"}).json()["token"]
    result = upload({"Authorization": "Bearer " + token}).json()
    assert len(result["good"]) == 2
    assert len(result["bad"]) == 5
