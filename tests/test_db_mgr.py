"""Test the frozen generic DB manager with a fake PyMySQL connection."""
import importlib.util
from pathlib import Path
import ssl
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

TEMPLATE = Path(__file__).resolve().parents[1] / 'components/templates/db-server/interface/DbMgr.py'


class DbMgrTests(unittest.TestCase):
    def setUp(self):
        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value.__enter__.return_value
        self.cursor.fetchall.return_value = [{'ok': 1}]
        self.cursor.lastrowid = 27
        fake = types.ModuleType('pymysql')
        fake.VERSION = (1, 2, 0, "final")
        fake.cursors = types.ModuleType('pymysql.cursors')
        fake.cursors.DictCursor = object()
        fake.connect = MagicMock(return_value=self.connection)
        self.fake = fake
        with patch.dict(sys.modules, {'pymysql': fake, 'pymysql.cursors': fake.cursors}):
            spec = importlib.util.spec_from_file_location('test_bmforge_dbmgr', TEMPLATE)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        self.module = module
        self.config = {'host': 'localhost', 'port': 3306, 'user': 'test',
                       'password': 'secret', 'database': 'testdb', 'unix_socket': '/run/mariadb.sock'}
        self.db = module.DbMgr(**self.config)

    def test_connection_uses_declared_session_defaults(self):
        self.assertEqual(self.fake.connect.call_args.kwargs['database'], 'testdb')
        self.assertEqual(self.fake.connect.call_args.kwargs['charset'], 'utf8mb4')
        self.assertEqual(self.fake.connect.call_args.kwargs['collation'], 'utf8mb4_unicode_ci')
        self.assertEqual(self.fake.connect.call_args.kwargs['init_command'], "SET time_zone = '+00:00'")
        self.assertTrue(self.fake.connect.call_args.kwargs['autocommit'])
        self.assertIn('STRICT_ALL_TABLES', self.fake.connect.call_args.kwargs['sql_mode'])

    def test_verified_tcp_and_explicit_local_socket(self):
        self.assertTrue(self.fake.connect.call_args.kwargs['ssl_disabled'])
        self.assertIsNone(self.fake.connect.call_args.kwargs['ssl'])
        cfg = dict(self.config, unix_socket=None, host='db.lab.osoyalce.com', ssl_ca='/lab/ca.pem')
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        with patch.object(ssl, 'create_default_context', return_value=context) as create:
            self.module.DbMgr(**cfg)
        create.assert_called_once_with(cafile=cfg['ssl_ca'])
        args = self.fake.connect.call_args.kwargs
        self.assertIs(args['ssl'], context)
        self.assertFalse(args['ssl_disabled'])
        self.assertEqual(args['host'], cfg['host'])
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertEqual(context.minimum_version, ssl.TLSVersion.TLSv1_3)

    def test_invalid_transport_or_driver_fails_before_connect(self):
        self.fake.connect.reset_mock()
        for changes in (dict(unix_socket=None), dict(unix_socket=''), dict(ssl_ca='/ca.pem'),
                        dict(unix_socket=None, ssl_ca='')):
            with self.assertRaises(ValueError):
                self.module.DbMgr(**dict(self.config, **changes))
        with self.assertRaises(FileNotFoundError):
            self.module.DbMgr(**dict(self.config, unix_socket=None, ssl_ca='/missing/ca.pem'))
        self.fake.VERSION = (1, 1, 2, 'final')
        with self.assertRaisesRegex(ValueError, 'PyMySQL'):
            self.module.DbMgr(**dict(self.config, unix_socket=None, ssl_ca='/lab/ca.pem'))
        self.fake.connect.assert_not_called()

    def test_sql_methods_have_bounded_cursors(self):
        self.cursor.execute.return_value = 5
        self.cursor.executemany.return_value = 7
        self.assertEqual(self.db.execute('DELETE FROM t WHERE id=%s', (5,)), 5)
        self.assertEqual(self.db.insert('INSERT INTO t (v) VALUES (%s)', ('a',)), 27)
        self.assertEqual(self.db.execute_many('INSERT INTO t (v) VALUES (%s)', [('a',), ('b',)]), 7)
        self.assertEqual(self.db.query('SELECT 1 AS ok'), [{'ok': 1}])
        self.assertEqual(self.cursor.execute.call_args.args, ('SELECT 1 AS ok', ()))
        self.assertTrue(self.connection.cursor.return_value.__exit__.called)

    def test_transaction_commits(self):
        with self.db.transaction():
            self.db.execute('UPDATE t SET value=%s WHERE id=%s', ('a', 1))
        self.connection.begin.assert_called_once_with()
        self.connection.commit.assert_called_once_with()
        self.connection.rollback.assert_not_called()

    def test_transaction_rolls_back_and_propagates(self):
        for rollback_error in (None, OSError('connection lost')):
            with self.subTest(rollback_error=rollback_error):
                self.connection.reset_mock()
                self.connection.rollback.side_effect = rollback_error
                original = RuntimeError('write failed')
                self.cursor.execute.side_effect = original
                with self.assertRaises(RuntimeError) as raised:
                    with self.db.transaction():
                        self.db.execute('UPDATE t SET value=%s WHERE id=%s', ('a', 1))
                self.assertIs(raised.exception, original)
                self.connection.rollback.assert_called_once_with()
                self.connection.commit.assert_not_called()
                if rollback_error:
                    self.assertIn('discard this connection', ' '.join(original.__notes__))

    def test_read_only_transaction(self):
        with self.db.transaction(read_only=True):
            self.db.query('SELECT 1 AS ok')
        self.connection.begin.assert_not_called()
        self.assertEqual(self.cursor.execute.call_args_list[0].args[0], 'START TRANSACTION READ ONLY')
        self.connection.commit.assert_called_once_with()

    def test_health_uses_the_same_connection(self):
        self.assertTrue(self.db.health())
        self.fake.connect.assert_called_once()
        self.cursor.execute.assert_called_with('SELECT 1 AS ok', ())
        self.cursor.fetchall.return_value = [{'ok': 0}]
        self.assertFalse(self.db.health())

    def test_connection_closes_with_context(self):
        with self.module.DbMgr(**self.config):
            pass
        self.connection.close.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
