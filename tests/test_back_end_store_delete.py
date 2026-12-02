import unittest

from backEnd import delete_store


class FakeCursor:
    def __init__(self, results):
        self.results = iter(results)
        self.rowcount = 0
        self.closed = False

    def execute(self, statement, parameters):
        del statement, parameters

    def fetchone(self):
        return next(self.results)

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, results):
        self.fake_cursor = FakeCursor(results)
        self.commits = 0
        self.rollbacks = 0

    def cursor(self):
        return self.fake_cursor

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class DeleteStoreTests(unittest.TestCase):
    def test_referenced_store_returns_clear_error(self):
        connection = FakeConnection([(3,), (1,), (0,)])

        with self.assertRaisesRegex(
            ValueError,
            "Cannot delete store S001: it is referenced by 3 sale\\(s\\)",
        ):
            delete_store(connection, "S001")

        self.assertEqual(connection.rollbacks, 1)

    def test_missing_store_returns_clear_error(self):
        connection = FakeConnection([(0,), (0,), (0,)])

        with self.assertRaisesRegex(ValueError, "Store does not exist"):
            delete_store(connection, "missing")

        self.assertEqual(connection.rollbacks, 1)


if __name__ == "__main__":
    unittest.main()
