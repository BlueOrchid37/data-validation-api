# Automatic tests. Run with:  pytest
from fastapi.testclient import TestClient

import database

database.DB_FILE = "test.db"  # never touch the real database

from main import app  # noqa: E402

client = TestClient(app)


def setup_function():
    database.create_table()
    database.run("DELETE FROM products")  # start every test empty


def test_upload_report():
    with open("sample_data.csv", "rb") as f:
        result = client.post("/upload", files={"file": ("sample_data.csv", f)}).json()
    assert result["saved"] == 2
    assert result["failed"] == 5


def test_create_update_delete():
    item = {"product_id": "A1", "name": "Pen", "price": "10",
            "quantity": "5", "email": "a@b.com"}
    assert client.post("/products", json=item).status_code == 201
    item["price"] = "12"
    assert client.put("/products/A1", json=item).json()["price"] == 12
    assert client.delete("/products/A1").status_code == 200
    assert client.get("/products/A1").status_code == 404
