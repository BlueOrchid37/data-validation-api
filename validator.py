# The rules: check one row of data.
import re

COLUMNS = ["product_id", "name", "price", "quantity", "email"]


def check_row(row):
    """Return a list of problems. An empty list means the row is correct."""
    errors = []
    for column in COLUMNS:
        if row[column] == "":
            errors.append(column + " is empty")

    if row["price"]:
        try:
            if not 0 < float(row["price"]) < float("inf"):
                errors.append("price must be more than 0")
        except ValueError:
            errors.append("price must be a number")

    if row["quantity"] and not re.fullmatch(r"[0-9]{1,9}", row["quantity"]):
        errors.append("quantity must be a whole number (0 or more)")

    if row["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", row["email"]):
        errors.append("email is not valid")
    return errors
