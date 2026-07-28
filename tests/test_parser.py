import unittest
from pathlib import Path

from parser import parse_schema


class ParseSchemaTest(unittest.TestCase):
    def test_parses_tables_and_foreign_keys(self):
        schema_sql = Path("schema.sql").read_text(encoding="utf-8")
        parsed = parse_schema(schema_sql)

        self.assertEqual(parsed["users"]["columns"], ["id", "name", "email"])
        self.assertEqual(parsed["orders"]["columns"], ["id", "user_id", "total"])
        self.assertEqual(
            parsed["orders"]["fks"],
            [{"column": "user_id", "ref_table": "users", "ref_column": "id"}],
        )


if __name__ == "__main__":
    unittest.main()
