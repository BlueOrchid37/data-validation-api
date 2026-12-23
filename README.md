# Data Validation App

Log in, upload a CSV or Excel file, and see which rows are wrong.
No database: results disappear when you close or refresh the page.
Built with FastAPI, JWT and plain HTML/JavaScript.

## Run on your computer
    pip install -r requirements.txt
    uvicorn main:app --reload
Open http://127.0.0.1:8000 and log in with `admin` / `admin123`.

## Host on Render
1. Push these files to GitHub.
2. On render.com: New > Web Service > pick your repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Environment variables: `APP_USERNAME`, `APP_PASSWORD`, `SECRET_KEY` (any long random text).

## Files
| File | Job |
|---|---|
| `index.html` | The page you see |
| `main.py` | The URLs |
| `auth.py` | Login and JWT |
| `validator.py` | The rules |
| `test_api.py` | Tests |
