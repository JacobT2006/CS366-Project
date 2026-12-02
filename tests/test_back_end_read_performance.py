import unittest

from backEnd import get_store_sales_summary, run_read_only_query


class FakeCursor:
    def __init__(self, rows=(), columns=()):
        self.rows = list(rows)
        self.description = [(column,) for column in columns]
        self.fetchmany_size = None
        self.statements = []
        self.closed = False

    def execute(self, statement, parameters=None):
        self.statements.append((statement, parameters))

    def fetchmany(self, size):
        self.fetchmany_size = size
        return self.rows[:size]

    def fetchall(self):
        return self.rows

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, cursor):
        self.fake_cursor = cursor

    def cursor(self):
        return self.fake_cursor


class ReadPerformanceTests(unittest.TestCase):
    def test_read_only_query_fetches_only_one_extra_row(self):
        cursor = FakeCursor(
            rows=[(1,), (2,), (3,)],
            columns=("value",),
        )

        columns, rows, has_more = run_read_only_query(
            FakeConnection(cursor),
            "SELECT value FROM items",
            row_limit=2,
        )

        self.assertEqual(columns, ("value",))
        self.assertEqual(rows, [(1,), (2,)])
        self.assertTrue(has_more)
        self.assertEqual(cursor.fetchmany_size, 3)
        self.assertTrue(cursor.closed)

    def test_store_summary_uses_one_query_for_all_display_fields(self):
        cursor = FakeCursor(
            rows=[("S001", "Store", "City", "Country", 4, 25.0)],
            columns=("store_id", "store_name", "city", "country", "total_sales", "gross_income"),
        )

        columns, rows = get_store_sales_summary(FakeConnection(cursor))

        self.assertEqual(
            columns,
            ("store_id", "store_name", "city", "country", "total_sales", "gross_income"),
        )
        self.assertEqual(rows[0][:4], ("S001", "Store", "City", "Country"))
        self.assertEqual(len(cursor.statements), 1)
        self.assertTrue(cursor.closed)


if __name__ == "__main__":
    unittest.main()
