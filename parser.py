import sqlglot
from sqlglot import exp


def parse_schema(sql_text):
    parsed = sqlglot.parse(sql_text)
    schema = {}

    for stmt in parsed:
        if not isinstance(stmt, exp.Create):
            continue

        schema_obj = stmt.this
        if not isinstance(schema_obj, exp.Schema):
            continue

        table = schema_obj.this.name
        columns = []
        fks = []

        for expr in schema_obj.expressions:
            if isinstance(expr, exp.ColumnDef):
                columns.append(expr.this.name)
            elif isinstance(expr, exp.ForeignKey):
                reference = expr.args.get("reference")
                if reference is None:
                    continue

                ref_schema = reference.this
                ref_table = ref_schema.this.name
                ref_column = ref_schema.expressions[0].name

                fks.append({
                    "column": expr.expressions[0].name,
                    "ref_table": ref_table,
                    "ref_column": ref_column,
                })

        schema[table] = {
            "columns": columns,
            "fks": fks,
        }

    return schema