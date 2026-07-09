import json
import unittest
from unittest.mock import patch

import generator as generator_module
from generator import apply_foreign_keys, should_use_llm_for_column


class ApplyForeignKeysTest(unittest.TestCase):
    def test_bulk_llm_generation_requests_multiple_values_in_one_call(self):
        def fake_post_to_ai(payload):
            self.assertEqual(payload["model"], "qwen2.5:7b")
            self.assertIn("3 realistic values", payload["prompt"])
            return '["Ada", "Grace", "Linus"]'

        with patch.object(generator_module, "_post_to_ai", side_effect=fake_post_to_ai), patch.object(generator_module, "USE_AI", True):
            values = generator_module.generate_llm_values("users", "name", 3)

        self.assertEqual(values, ["Ada", "Grace", "Linus"])

    def test_should_use_llm_for_textual_columns(self):
        self.assertTrue(should_use_llm_for_column("name"))
        self.assertTrue(should_use_llm_for_column("email"))
        self.assertTrue(should_use_llm_for_column("address"))
        self.assertFalse(should_use_llm_for_column("id"))
        self.assertFalse(should_use_llm_for_column("age"))

    def test_join_table_uses_relationship_pairs_from_parent_rows(self):
        schema = {
            "users": {"columns": ["id", "name"], "fks": []},
            "tags": {"columns": ["id", "name"], "fks": []},
            "user_tags": {
                "columns": ["id", "user_id", "tag_id"],
                "fks": [
                    {"column": "user_id", "ref_table": "users", "ref_column": "id"},
                    {"column": "tag_id", "ref_table": "tags", "ref_column": "id"},
                ],
            },
        }
        generated_data = {
            "users": [{"id": 1}, {"id": 2}],
            "tags": [{"id": 10}, {"id": 20}],
            "user_tags": [{"id": 1}, {"id": 2}],
        }

        apply_foreign_keys("user_tags", schema, generated_data)

        self.assertEqual(
            [(row["user_id"], row["tag_id"]) for row in generated_data["user_tags"]],
            [(1, 10), (2, 20)],
        )


if __name__ == "__main__":
    unittest.main()
