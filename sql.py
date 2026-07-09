def to_sql(table, rows):
    sql = []

    for row in rows:
        cols = ", ".join(row.keys())
        vals = ", ".join(
            f"'{v}'" if isinstance(v, str) else str(v)
            for v in row.values()
        )

        sql.append(f"INSERT INTO {table} ({cols}) VALUES ({vals});")

    return "\n".join(sql)