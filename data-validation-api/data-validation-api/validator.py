# This file does only one job: check if one row of data is correct.
import re

COLUMNS = ["product_id", "name", "price", "quantity", "email"]


def check_row(row):
    """Take one row (a dictionary of text) and return a list of problems.
    An empty list means the row is correct."""
    errors = []

    # Rule 1: no field can be empty
    for column in COLUMNS:
        if row.get(column, "").strip() == "":
            errors.append(column + " is empty")

    # Rule 2: price must be a number greater than 0
    price = row.get("price", "").strip()
    if price:
        try:
            number = float(price)
            if not 0 < number < float("inf"):
                errors.append("price must be more than 0")
        except ValueError:
            errors.append("price must be a number")

    # Rule 3: quantity must be a whole number, 0 or more
    quantity = row.get("quantity", "").strip()
    if quantity and not re.fullmatch(r"[0-9]{1,9}", quantity):
        errors.append("quantity must be a whole number (0 or more)")

    # Rule 4: email must look like name@site.com
    email = row.get("email", "").strip()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors.append("email is not valid")

    return errors
