import argparse
import sys

from parser import parse_schema
from generator import generate_table, apply_foreign_keys
from sql import to_sql


def generate(schema: str, rows: int = 100):
    with open(schema, encoding="utf-8") as f:
        sql_text = f.read()

    parsed = parse_schema(sql_text)

    data = {}

    for table in parsed:
        data[table] = generate_table(table, parsed, rows)

    for table in parsed:
        apply_foreign_keys(table, parsed, data)

    output = ""
    for table in parsed:
        output += to_sql(table, data[table]) + "\n"

    with open("seed.sql", "w", encoding="utf-8") as f:
        f.write(output)

    print("Generated seed.sql")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)

    if argv and argv[0] == "generate":
        if len(argv) < 2:
            raise SystemExit("Usage: python cli.py generate SCHEMA [--rows N]")
        schema = argv[1]
        argv = argv[2:]
    elif argv:
        schema = argv[0]
        argv = argv[1:]
    else:
        raise SystemExit("Usage: python cli.py generate SCHEMA [--rows N]")

    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--rows", type=int, default=100)
    args, extras = parser.parse_known_args(argv)

    if extras:
        raise SystemExit(f"Unexpected arguments: {' '.join(extras)}")

    generate(schema, rows=args.rows)


if __name__ == "__main__":
    main()