# The API. Nothing is saved: the file is checked and then forgotten.
import io
import secrets

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

import auth
from validator import COLUMNS, check_row

app = FastAPI(title="Data Validation App")


class Login(BaseModel):
    username: str
    password: str


@app.get("/")
def home():
    return FileResponse("index.html")


@app.post("/login")
def login(data: Login):
    user_ok = secrets.compare_digest(data.username.encode(), auth.USERNAME.encode())
    pass_ok = secrets.compare_digest(data.password.encode(), auth.PASSWORD.encode())
    if not (user_ok and pass_ok):
        raise HTTPException(401, "Wrong username or password")
    return {"token": auth.create_token(data.username)}


@app.post("/validate")
def validate(file: UploadFile, user: str = Depends(auth.require_login)):
    content = file.file.read(2_000_001)
    if len(content) > 2_000_000:
        raise HTTPException(400, "File is bigger than 2 MB")

    name = file.filename.lower()
    if not name.endswith((".csv", ".xlsx")):
        raise HTTPException(400, "Please upload a .csv or .xlsx file")
    reader = pd.read_csv if name.endswith(".csv") else pd.read_excel
    try:
        table = reader(io.BytesIO(content), dtype=str, keep_default_na=False)
    except Exception:
        raise HTTPException(400, "Could not read this file")

    missing = [c for c in COLUMNS if c not in table.columns]
    if missing:
        raise HTTPException(400, "Missing columns: " + ", ".join(missing))

    good, bad, seen = [], [], set()
    for number, row in enumerate(table[COLUMNS].to_dict("records"), start=2):
        row = {key: str(value).strip() for key, value in row.items()}
        errors = check_row(row)
        if row["product_id"] and row["product_id"] in seen:
            errors.append("product_id is repeated in this file")
        seen.add(row["product_id"])

        if errors:
            bad.append({"row": number, "errors": errors})
        else:
            good.append(row)

    return {"total": len(table), "good": good, "bad": bad}
