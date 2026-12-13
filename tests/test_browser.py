"""Exercise the browser's boundaries and its real, read-only MariaDB path."""

from dataclasses import replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bmforge.constants.DDesktop import DDesktop
from bmforge.constants.DText import DText
from bmforge.entity.UseCase import UseCase
from bmforge.entity.UseCaseView import UseCaseView
from bmforge.interface.Configuration import Configuration
from bmforge.interface.Localizer import Localizer
from bmforge.interface.UseCaseDb import UseCaseDb
from bmforge.interface.UseCasePage import UseCasePage


ROOT = Path(__file__).resolve().parents[1]


def sample_view():
    return UseCaseView("bmforge", "BMForge", "Project model", (
        UseCase("UC-001", "Browse use cases", "human", "Human", "Understand intent",
                "The model is available", "The model is unchanged", ("Open BMForge", "Read a use case")),
    ))


class BrowserBoundaryTests(unittest.TestCase):
    def test_application_data_is_inert_and_unicode_round_trips(self):
        view = sample_view()
        hostile = '</script><script>alert("injected")</script> — café'
        view = replace(view, use_cases=(replace(view.use_cases[0], goal=hostile),))
        html = UseCasePage(Localizer(DDesktop.LOCALES_DIR), "en").render(view)
        self.assertNotIn(hostile, html)
        encoded = html.split('<script id="model-data" type="application/json">', 1)[1].split('</script>', 1)[0]
        self.assertEqual(json.loads(encoded)["model"]["use_cases"][0]["goal"], hostile)

    def test_english_catalogue_matches_message_keys(self):
        values = json.loads((DDesktop.LOCALES_DIR / 'en.json').read_text())
        self.assertEqual(set(values), {key.value for key in DText})

    def test_required_template_copies_are_unchanged(self):
        for name, source in (("DbMgr.py", "db-server"), ("Localizer.py", "localization")):
            self.assertEqual((ROOT / 'bmforge/interface' / name).read_bytes(),
                             (ROOT / 'components/templates' / source / 'interface' / name).read_bytes())

    def test_missing_required_renderer_fails_visibly(self):
        with patch.object(DDesktop, 'REQUIRED_ASSETS', ('missing-renderer.js',)):
            with self.assertRaises(FileNotFoundError):
                UseCasePage(Localizer(DDesktop.LOCALES_DIR), 'en').render(sample_view())

    def test_configuration_requires_explicit_secrets_and_valid_external_values(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'connection.json'
            settings = json.loads((ROOT / 'conf/bmforge.example.json').read_text())
            path.write_text(json.dumps(settings))
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaisesRegex(ValueError, 'BMFORGE_DB_PASSWORD'):
                    Configuration(path)
            with patch.dict(os.environ, {'BMFORGE_DB_PASSWORD': 'secret-for-test'}):
                self.assertEqual(Configuration(path).database['password'], 'secret-for-test')
                settings['database']['port'] = True
                path.write_text(json.dumps(settings))
                with self.assertRaisesRegex(ValueError, 'database.port'):
                    Configuration(path)


@unittest.skipUnless(os.environ.get('BMFORGE_TEST_CONFIG'), 'Set BMFORGE_TEST_CONFIG for an isolated model database')
class BrowserDatabaseTests(unittest.TestCase):
    def setUp(self):
        from bmforge.interface.DbMgr import DbMgr
        self.database = DbMgr(**Configuration(os.environ['BMFORGE_TEST_CONFIG']).database)
        self.addCleanup(self.database.close)

    def test_real_model_load_and_database_charset(self):
        view = UseCaseDb(self.database).load('bmforge')
        self.assertEqual(view.title, 'BMForge')
        self.assertEqual(view.use_cases[0].id, 'UC-001')
        self.assertEqual(view.use_cases[0].actor_name, 'Human')
        self.assertEqual(len(view.use_cases[0].basic_flow), 4)
        self.assertTrue(self.database.health())
        settings = self.database.query('SELECT @@character_set_connection AS charset, @@collation_connection AS collation')[0]
        self.assertEqual(settings, {'charset': 'utf8mb4', 'collation': 'utf8mb4_unicode_ci'})
        columns = self.database.query(
            'SELECT DISTINCT COLLATION_NAME AS collation FROM information_schema.COLUMNS '
            'WHERE TABLE_SCHEMA = DATABASE() AND COLLATION_NAME IS NOT NULL')
        self.assertEqual(columns, [{'collation': 'utf8mb4_unicode_ci'}])

    def test_browser_account_cannot_update_model(self):
        import pymysql
        with self.assertRaises(pymysql.MySQLError):
            self.database.execute("UPDATE project SET title = title WHERE id = %s", ('bmforge',))

    def test_missing_project_and_sql_like_ids_are_not_disguised(self):
        with self.assertRaises(LookupError):
            UseCaseDb(self.database).load("bmforge' OR '1'='1")
        self.assertEqual(UseCaseDb(self.database).load('bmforge').id, 'bmforge')


if __name__ == '__main__':
    unittest.main()
