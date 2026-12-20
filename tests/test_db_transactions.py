"""Exercise the canonical manager with two connections to an explicit scratch database."""

import os
import unittest

from bmforge.interface.Configuration import Configuration


@unittest.skipUnless(os.environ.get("BMFORGE_TEST_TRANSACTION_CONFIG"),
                     "Set BMFORGE_TEST_TRANSACTION_CONFIG for a disposable MariaDB schema")
class TransactionTests(unittest.TestCase):
    def setUp(self):
        from bmforge.interface.DbMgr import DbMgr

        settings = Configuration(os.environ["BMFORGE_TEST_TRANSACTION_CONFIG"]).database
        if settings["database"] != "bmforge_test_transactions" or "unix_socket" not in settings:
            self.fail("Use the dedicated bmforge_test_transactions schema on a private Unix socket")
        self.writer = self.enterContext(DbMgr(**settings))
        self.observer = self.enterContext(DbMgr(**settings))
        # A collision must stop setup before registering any teardown.
        self.writer.execute("CREATE TABLE transaction_probe (id INT PRIMARY KEY) "
                            "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci")
        self.addCleanup(self.writer.execute, "DROP TABLE transaction_probe")

    def write_pair(self):
        for key in (1, 2):
            self.writer.execute("INSERT INTO transaction_probe (id) VALUES (%s)", (key,))
        self.assertEqual(self.writer.query("SELECT id FROM transaction_probe ORDER BY id"),
                         [{"id": 1}, {"id": 2}])
        self.assertEqual(self.observer.query("SELECT id FROM transaction_probe"), [])

    def assert_neither_session_sees_rows(self):
        self.assertEqual(self.writer.query("SELECT id FROM transaction_probe"), [])
        self.assertEqual(self.observer.query("SELECT id FROM transaction_probe"), [])

    def test_commit_publishes_both_rows(self):
        with self.writer.transaction():
            self.write_pair()
        self.assertEqual(self.observer.query("SELECT id FROM transaction_probe ORDER BY id"),
                         [{"id": 1}, {"id": 2}])

    def test_interruption_leaves_neither_row(self):
        interrupted = RuntimeError("interrupted after two writes")
        with self.assertRaises(RuntimeError) as error:
            with self.writer.transaction():
                self.write_pair()
                raise interrupted
        self.assertIs(error.exception, interrupted)
        self.assert_neither_session_sees_rows()

    def test_rejected_write_rolls_back_previous_writes(self):
        from pymysql.err import IntegrityError

        with self.assertRaises(IntegrityError) as error:
            with self.writer.transaction():
                self.write_pair()
                self.writer.execute("INSERT INTO transaction_probe (id) VALUES (1)")
        self.assertEqual(error.exception.args[0], 1062)  # Duplicate primary key
        self.assert_neither_session_sees_rows()
