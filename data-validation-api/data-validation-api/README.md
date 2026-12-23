# Data Validation API

## Problem
Wrong data in a spreadsheet (empty names, negative prices, bad emails) causes wrong reports.

## Solution
Upload a CSV or Excel file. The API checks every row, saves the correct ones
and tells you exactly what is wrong with the others.

## How to run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. `python -m venv venv`
4. Windows: `venv\Scripts\activate`  |  Mac/Linux: `source venv/bin/activate`
5. `pip install -r requirements.txt`
6. `uvicorn main:app --reload`
7. Open http://127.0.0.1:8000/docs

## Try it
In the /docs page: POST /upload → "Try it out" → choose `sample_data.csv` → Execute.
You should see 2 rows saved and 5 rows failed.
(Upload it again and all 7 fail, because the products already exist.)

## How it works
File → `main.py` reads it → `validator.py` checks each row → `database.py` saves it

| File | Job |
|---|---|
| `main.py` | The URLs (API) |
| `validator.py` | The rules |
| `database.py` | Save and read data (SQLite) |
| `test_api.py` | Automatic tests (`pytest`) |

## URLs
| Method | URL | What it does |
|---|---|---|
| POST | /upload | Check a file and save good rows |
| POST | /products | Add one product |
| GET | /products | Show all |
| GET | /products/{id} | Show one |
| PUT | /products/{id} | Change one |
| DELETE | /products/{id} | Remove one |

## Next steps
MySQL, JWT login with Admin/User roles, Docker, deploy on Render.
