"""Exercise the browser's boundaries and its real, read-only MariaDB path."""

from dataclasses import replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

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
    def test_flow_steps_stay_ordered_and_belong_to_their_use_case(self):
        database = MagicMock()
        case = vars(sample_view().use_cases[0]).copy()
        del case['basic_flow']
        database.query.side_effect = [
            [dict(id='bmforge', title='BMForge', description='Project model')],
            [case, dict(case, id='UC-002'), dict(case, id='UC-003')],
            [dict(use_case_id='UC-001', description='Open'),
             dict(use_case_id='UC-001', description='Choose'),
             dict(use_case_id='UC-003', description='Close')],
        ]
        view = UseCaseDb(database).load('bmforge')
        self.assertEqual([case.basic_flow for case in view.use_cases], [('Open', 'Choose'), (), ('Close',)])

    def test_application_data_is_inert_and_unicode_round_trips(self):
        view = sample_view()
        hostile = '</script><script>alert("injected")</script> — café'
        view = replace(view, use_cases=(replace(view.use_cases[0], goal=hostile),))
        with patch.object(UseCasePage, 'check_assets'):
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
        page = UseCasePage(Localizer(DDesktop.LOCALES_DIR), 'en')
        with TemporaryDirectory(prefix='renderer assets ') as folder, patch.object(DDesktop, 'BMUML_DIR', Path(folder)):
            root = Path(folder)
            marker = root / '.deployment-version'
            with self.assertRaisesRegex(FileNotFoundError, 'deployment-version'):
                page.render(sample_view())
            marker.write_text('9.9.9')
            with self.assertRaisesRegex(ValueError, 'expected BMUml'):
                page.render(sample_view())
            marker.write_text(DDesktop.BMUML_VERSION + '\n')
            assets = [root / 'bmuml' / name for name in
                      ('bmuml.css', 'vendor/cytoscape-3.34.3.min.js', 'bmuml.js')]
            for asset in assets:
                asset.parent.mkdir(parents=True, exist_ok=True)
                asset.write_text('fixture')
            html = page.render(sample_view())
            self.assertLess(html.index(assets[1].as_uri()), html.index(assets[2].as_uri()))
            self.assertLess(html.index(assets[2].as_uri()), html.index('src="app.js"'))
            for asset in assets:
                with self.subTest(asset=asset):
                    self.assertIn(asset.as_uri(), html)
                    asset.unlink()
                    with self.assertRaises(FileNotFoundError) as failure:
                        page.render(sample_view())
                    self.assertEqual(Path(failure.exception.filename), asset)
                    asset.write_text('')
                    with self.assertRaisesRegex(ValueError, 'Empty browser asset'):
                        page.render(sample_view())
                    asset.write_text('fixture')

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
                db = settings['database']
                self.assertEqual(Configuration(path).database['ssl_ca'], db['ssl_ca'])
                for ca in ('', 'relative.pem', None):
                    db['ssl_ca'] = ca
                    path.write_text(json.dumps(settings))
                    with self.assertRaisesRegex(ValueError, 'ssl_ca'):
                        Configuration(path)
                db['unix_socket'] = '/run/mariadb.sock'
                path.write_text(json.dumps(settings))
                with self.assertRaisesRegex(ValueError, 'ssl_ca'):
                    Configuration(path)
                del db['ssl_ca']
                path.write_text(json.dumps(settings))
                self.assertEqual(Configuration(path).database['unix_socket'], db['unix_socket'])
                settings['database']['port'] = True
                path.write_text(json.dumps(settings))
                with self.assertRaisesRegex(ValueError, 'database.port'):
                    Configuration(path)


@unittest.skipUnless(os.environ.get('BMFORGE_TEST_CONFIG'), 'Set BMFORGE_TEST_CONFIG for an isolated model database')
class BrowserDatabaseTests(unittest.TestCase):
    def setUp(self):
        from bmforge.interface.DbMgr import DbMgr
        self.settings = Configuration(os.environ['BMFORGE_TEST_CONFIG']).database
        self.database = DbMgr(**self.settings)
        self.addCleanup(self.database.close)

    def test_snapshot_completes_one_transaction(self):
        def commits():
            return int(self.database.query("SHOW SESSION STATUS LIKE 'Com_commit'")[0]['Value'])

        before = commits()
        self.assertEqual(UseCaseDb(self.database).load('bmforge').id, 'bmforge')
        self.assertEqual(commits(), before + 1)
        self.assertEqual(self.database.query('SELECT @@in_transaction AS active'), [{'active': 0}])

    def test_real_model_load_and_database_charset(self):
        view = UseCaseDb(self.database).load('bmforge')
        self.assertEqual(view.title, 'BMForge')
        self.assertEqual(view.use_cases[0].id, 'UC-001')
        self.assertEqual(view.use_cases[0].actor_name, 'Human')
        self.assertEqual(len(view.use_cases[0].basic_flow), 4)
        self.assertTrue(self.database.health())
        if 'ssl_ca' in self.settings:
            self.assertEqual(self.database.query("SHOW SESSION STATUS LIKE 'Ssl_version'")[0]['Value'], 'TLSv1.3')
            self.assertTrue(self.database.query("SHOW SESSION STATUS LIKE 'Ssl_cipher'")[0]['Value'])
        settings = self.database.query('SELECT @@character_set_connection AS charset, @@collation_connection AS collation')[0]
        self.assertEqual(settings, {'charset': 'utf8mb4', 'collation': 'utf8mb4_unicode_ci'})
        columns = self.database.query(
            'SELECT DISTINCT COLLATION_NAME AS collation FROM information_schema.COLUMNS '
            'WHERE TABLE_SCHEMA = DATABASE() AND COLLATION_NAME IS NOT NULL')
        self.assertEqual(columns, [{'collation': 'utf8mb4_unicode_ci'}])

    def test_browser_account_cannot_update_model(self):
        import pymysql
        from pymysql.constants import ER
        before = UseCaseDb(self.database).load('bmforge')
        with self.assertRaises(pymysql.MySQLError) as refusal:
            self.database.execute("UPDATE project SET title = title WHERE id = %s", ('bmforge',))
        self.assertEqual(refusal.exception.args[0], ER.TABLEACCESS_DENIED_ERROR)
        self.assertEqual(UseCaseDb(self.database).load('bmforge'), before)

    def test_missing_project_and_sql_like_ids_are_not_disguised(self):
        with self.assertRaises(LookupError):
            UseCaseDb(self.database).load("bmforge' OR '1'='1")
        self.assertEqual(UseCaseDb(self.database).load('bmforge').id, 'bmforge')


if __name__ == '__main__':
    unittest.main()
