import json
import os
import random
import re
import urllib.error
import urllib.request

from faker import Faker

fake = Faker()

AI_PROVIDER = os.getenv("AI_PROVIDER", "ollama").lower()
AI_BASE_URL = os.getenv("AI_BASE_URL", os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"))
AI_MODEL = os.getenv("AI_MODEL", os.getenv("OLLAMA_MODEL", "qwen2.5:7b"))
AI_TIMEOUT_SECONDS = int(os.getenv("AI_TIMEOUT_SECONDS", os.getenv("OLLAMA_TIMEOUT_SECONDS", "45")))
USE_AI = os.getenv("USE_AI", os.getenv("USE_OLLAMA", "1")).lower() not in {"0", "false", "no"}
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_API_PATH = os.getenv("AI_API_PATH", "/api/generate")


def should_use_llm_for_column(column):
    name = column.lower()
    if name in {"id", "pk", "primary_key"}:
        return False

    text_like_tokens = {
        "name",
        "email",
        "address",
        "city",
        "country",
        "state",
        "street",
        "zip",
        "postal",
        "phone",
        "company",
        "title",
        "username",
        "description",
        "bio",
        "summary",
        "slug",
        "product",
        "job",
    }

    return any(token in name for token in text_like_tokens)


def _post_to_ai(payload):
    url = f"{AI_BASE_URL.rstrip('/')}{AI_API_PATH}"
    headers = {"Content-Type": "application/json"}
    if AI_API_KEY:
        headers["Authorization"] = f"Bearer {AI_API_KEY}"

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=AI_TIMEOUT_SECONDS) as response:
        body = json.loads(response.read().decode("utf-8"))
        if isinstance(body, dict):
            for key in ("response", "text", "content"):
                value = body.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
            if isinstance(body.get("choices"), list) and body["choices"]:
                choice = body["choices"][0]
                if isinstance(choice, dict):
                    for key in ("text", "message", "content"):
                        value = choice.get(key)
                        if isinstance(value, str) and value.strip():
                            return value.strip()
                    if isinstance(choice.get("message"), dict):
                        content = choice["message"].get("content")
                        if isinstance(content, str) and content.strip():
                            return content.strip()
        return ""


def generate_llm_values(table, column, count):
    if not USE_AI or count <= 0:
        return []

    prompt = (
        f"Generate {count} realistic values for a SQL column named '{column}' "
        f"in a table named '{table}'. Return a JSON array of strings with exactly {count} items. "
        "No explanation, no markdown."
    )

    payload = {
        "model": AI_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.8},
    }

    if AI_PROVIDER != "ollama":
        payload = {
            "model": AI_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "temperature": 0.8,
        }

    try:
        response_text = _post_to_ai(payload)
        if not response_text:
            return []

        cleaned = response_text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned).strip()

        parsed = json.loads(cleaned)
        if isinstance(parsed, list):
            return [str(value).strip() for value in parsed[:count] if str(value).strip()]
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError):
        return []

    return []


def generate_fallback_value(table, column, row_idx):
    if "email" in column.lower():
        return fake.email()
    if "name" in column.lower():
        return fake.name()
    if "address" in column.lower():
        return fake.address().replace("\n", " ")
    if "city" in column.lower():
        return fake.city()
    if "country" in column.lower():
        return fake.country()
    if "phone" in column.lower():
        return fake.phone_number()
    if "company" in column.lower():
        return fake.company()
    return fake.word().title() if should_use_llm_for_column(column) else random.randint(1, 100)


def generate_table(table, schema, n=100):
    rows = []
    llm_column_values = {}

    for col in schema[table]["columns"]:
        if should_use_llm_for_column(col):
            llm_column_values[col] = generate_llm_values(table, col, n)

    for i in range(n):
        row = {}

        for col in schema[table]["columns"]:
            if col == "id":
                row[col] = i + 1
            elif col in llm_column_values:
                values = llm_column_values[col]
                if i < len(values) and values[i]:
                    row[col] = values[i]
                else:
                    row[col] = generate_fallback_value(table, col, i)
            else:
                row[col] = generate_fallback_value(table, col, i)

        rows.append(row)

    return rows


def is_join_table(table, schema):
    fks = schema[table].get("fks", [])
    if len(fks) < 2:
        return False

    fk_columns = {fk["column"] for fk in fks}
    non_fk_columns = [
        col for col in schema[table]["columns"] if col != "id" and col not in fk_columns
    ]
    return not non_fk_columns


def apply_foreign_keys(table, schema, generated_data):
    if is_join_table(table, schema):
        apply_many_to_many_relationships(table, schema, generated_data)
        return

    for fk in schema[table]["fks"]:
        ref_table = fk["ref_table"]
        ref_values = [row[fk["ref_column"]] for row in generated_data[ref_table]]

        for row in generated_data[table]:
            row[fk["column"]] = random.choice(ref_values)


def apply_many_to_many_relationships(table, schema, generated_data):
    for idx, row in enumerate(generated_data[table]):
        for fk in schema[table]["fks"]:
            ref_table = fk["ref_table"]
            ref_values = [row_data[fk["ref_column"]] for row_data in generated_data[ref_table]]
            if not ref_values:
                continue
            row[fk["column"]] = ref_values[idx % len(ref_values)]