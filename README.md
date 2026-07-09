# realistic_seeder

Created by Mostafa Jomaa.

A small Python tool that reads an SQL schema, generates realistic fake rows, and writes them back as SQL INSERT statements.

It supports:

- parsing CREATE TABLE statements from SQL files
- generating data for normal tables
- handling foreign keys
- supporting many-to-many join tables
- optionally generating more realistic text values through an AI provider

## Features

- Parse SQL schema files with sqlglot
- Generate rows for each table
- Fill foreign-key columns using existing row values
- Generate join-table rows for many-to-many relationships
- Use AI-generated values for text-like columns such as names, emails, addresses, and company names
- Fall back to Faker when AI generation is unavailable

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

If you do not have a requirements file yet, install the needed packages manually:

```bash
pip install typer sqlglot faker
```

## Usage

Generate seed SQL from a schema file:

```bash
python3 ./cli.py generate ./schema.sql --rows 50
```

This will create a file named `seed.sql` in the current directory.

## AI-backed generation

The generator can optionally use an AI provider for more realistic values.

### Default: Ollama

If you have Ollama running locally, you can use the default settings:

```bash
export USE_AI=1
export AI_PROVIDER=ollama
export AI_BASE_URL=http://127.0.0.1:11434
export AI_MODEL=qwen2.5:7b
```

Then run:

```bash
python3 ./cli.py generate ./schema.sql --rows 50
```

### Other providers

You can also point the generator at any compatible HTTP API:

```bash
export USE_AI=1
export AI_PROVIDER=openai
export AI_BASE_URL="https://api.openai.com/v1"
export AI_MODEL="gpt-4o-mini"
export AI_API_KEY="your-api-key"
export AI_API_PATH="/chat/completions"
```

## Example schema

```sql
CREATE TABLE users (
  id INT PRIMARY KEY,
  name TEXT,
  email TEXT
);

CREATE TABLE orders (
  id INT PRIMARY KEY,
  user_id INT,
  total INT,
  FOREIGN KEY (user_id) REFERENCES users(id)
);
```

## Testing

Run the test suite:

```bash
python3 -m pytest -q
```

## Project structure

- cli.py: command-line entry point
- generator.py: row generation and foreign-key handling
- parser.py: schema parsing
- sql.py: SQL serialization
- graph.py: dependency graph helpers
- schema.sql: sample schema
