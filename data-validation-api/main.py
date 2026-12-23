# This is the API. Each function below is one URL.
import io

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel

import database
from validator import COLUMNS, check_row

app = FastAPI(title="Data Validation API")
database.create_table()


class Product(BaseModel):
    """The shape of the data a user sends. Text, so our own rules can check it."""
    product_id: str
    name: str
    price: str
    quantity: str
    email: str


def clean(row):
    """Remove extra spaces from every value."""
    return {key: value.strip() for key, value in row.items()}


# ---------- Upload a file ----------
@app.post("/upload")
def upload(file: UploadFile):
    # 1. Read the file into a table
    content = io.BytesIO(file.file.read())
    filename = file.filename.lower()
    try:
        if filename.endswith(".csv"):
            table = pd.read_csv(content, dtype=str, keep_default_na=False)
        elif filename.endswith(".xlsx"):
            table = pd.read_excel(content, dtype=str, keep_default_na=False)
        else:
            raise HTTPException(400, "Please upload a .csv or .xlsx file")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "Could not read this file")

    # 2. Are all the columns there?
    missing = [c for c in COLUMNS if c not in table.columns]
    if missing:
        raise HTTPException(400, f"Missing columns: {missing}")

    # 3. Check each row. Save good rows, report bad rows.
    saved = 0
    report = []
    rows = table[COLUMNS].to_dict("records")
    for number, row in enumerate(rows, start=2):  # row 1 is the heading
        row = clean(row)
        errors = check_row(row)
        if database.get_one(row["product_id"]):
            errors.append("product_id already exists")

        if errors:
            report.append({"row": number, "errors": errors})
        else:
            database.add(row)
            saved += 1

    return {"total": len(rows), "saved": saved,
            "failed": len(report), "errors": report}


# ---------- CRUD: Create, Read, Update, Delete ----------
@app.post("/products", status_code=201)
def create_product(product: Product):
    row = clean(product.model_dump())
    errors = check_row(row)
    if errors:
        raise HTTPException(400, errors)
    if database.get_one(row["product_id"]):
        raise HTTPException(400, "product_id already exists")
    database.add(row)
    return database.get_one(row["product_id"])


@app.get("/products")
def list_products():
    return database.get_all()


@app.get("/products/{product_id}")
def read_product(product_id: str):
    product = database.get_one(product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    return product


@app.put("/products/{product_id}")
def update_product(product_id: str, product: Product):
    read_product(product_id)  # gives 404 if it does not exist
    row = clean(product.model_dump())
    row["product_id"] = product_id  # the ID cannot be changed
    errors = check_row(row)
    if errors:
        raise HTTPException(400, errors)
    database.update(row)
    return database.get_one(product_id)


@app.delete("/products/{product_id}")
def delete_product(product_id: str):
    read_product(product_id)
    database.delete(product_id)
    return {"message": "Deleted"}
