"""Runs the whole pipeline: generate data -> validate -> load into SQLite and query."""
import generate_data
import load_and_query
import validate


def main():
    generate_data.main()
    validate.main()
    load_and_query.main()


if __name__ == "__main__":
    main()
