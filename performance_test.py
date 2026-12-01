"""Run the five selected reports before and after secondary index creation."""

from __future__ import annotations

import time

from dotenv import load_dotenv

from backEnd import connect
from query_catalog import load_queries


SELECTED = ("Q01", "Q02", "Q03", "Q04", "Q06")


def median_runtime(connection, sql: str) -> tuple[float, str]:
    cursor = connection.cursor()
    samples: list[float] = []
    try:
        cursor.execute(sql)
        cursor.fetchall()
        for _ in range(3):
            started = time.perf_counter()
            cursor.execute(sql)
            cursor.fetchall()
            samples.append((time.perf_counter() - started) * 1000)
        ordered = sorted(samples)
        cursor.execute("EXPLAIN FORMAT=JSON " + sql.rstrip().rstrip(";"))
        plan_row = cursor.fetchone()
        plan = str(plan_row[0]) if plan_row else ""
        return ordered[1], plan
    finally:
        cursor.close()


def main() -> int:
    load_dotenv()
    connection = connect()
    definitions = {query.query_id: query for query in load_queries()}
    try:
        print("Run with a clean pre-index database before this script:")
        for query_id in SELECTED:
            runtime, plan = median_runtime(connection, definitions[query_id].sql)
            print(query_id, f"{runtime:.3f} ms", plan)
    finally:
        connection.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
