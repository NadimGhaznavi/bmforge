"""Opt-in offline installation lifecycle with real pinned packages and MariaDB."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
ENABLED = bool(os.environ.get('BMFORGE_TEST_CONFIG') and os.environ.get('BMFORGE_TEST_WHEELS'))


@unittest.skipUnless(ENABLED, 'Provide an isolated BMFORGE_TEST_CONFIG and offline BMFORGE_TEST_WHEELS')
class BrowserLifecycleTests(unittest.TestCase):
    def test_real_install_upgrade_failure_and_uninstall_preserve_model(self):
        spec = importlib.util.spec_from_file_location('browser_installation', ROOT / 'scripts/install.py')
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        configuration = Path(os.environ['BMFORGE_TEST_CONFIG']).resolve()
        wheels = str(Path(os.environ['BMFORGE_TEST_WHEELS']).resolve())
        with TemporaryDirectory(prefix='bmforge-browser-lifecycle-') as temporary:
            root = Path(temporary)
            checkout, destination = root / 'checkout', root / 'installed browser'
            commands = root / 'commands with spaces'
            command = commands / 'bmforge'
            checkout.mkdir()
            for name in installer.COPY_TREES:
                shutil.copytree(ROOT / name, checkout / name,
                                ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            for name in (*installer.COPY_FILES, 'requirements.txt'):
                (checkout / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / name, checkout / name)
            environment = {'PIP_NO_INDEX': '1', 'PIP_FIND_LINKS': wheels,
                           'PIP_DISABLE_PIP_VERSION_CHECK': '1'}
            with patch.dict(os.environ, environment):
                operation = installer.Installation(checkout, destination=destination, configuration=configuration,
                                                   command_directory=commands)
                operation.apply('install', check=True)
                self.assertFalse(destination.exists())
                self.assertFalse(commands.exists())
                operation.apply('install')
                self.assertTrue(command.is_symlink())
                self.assertEqual(command.readlink(), destination / 'scripts/bmforge')
                self.assertTrue(os.access(command, os.X_OK))
                operation.apply('install')
                marker = destination / installer.VERSION_MARKER
                original_version = marker.read_text()
                live_config = destination / 'conf/bmforge.json'
                original_configuration = live_config.read_bytes()
                constants = checkout / operation.version_file
                constants.write_text(constants.read_text().replace(
                    f'VERSION: Final[str] = "{original_version.strip()}"', 'VERSION: Final[str] = "9.9.9"'))
                changed = json.loads(original_configuration)
                changed['database']['database'] = 'bmforge_missing_for_test'
                live_config.write_text(json.dumps(changed))
                upgrade = installer.Installation(checkout, destination=destination, command_directory=commands)
                with self.assertRaises(subprocess.CalledProcessError):
                    upgrade.apply('upgrade')
                self.assertEqual(marker.read_text(), original_version)
                live_config.write_bytes(original_configuration)
                upgrade.apply('upgrade')
                self.assertEqual(marker.read_text().strip(), '9.9.9')
                self.assertEqual(live_config.read_bytes(), original_configuration)

                hidden = checkout.with_name('checkout-unavailable')
                checkout.rename(hidden)
                command_environment = installer.Installation.python_environment()
                command_environment['PATH'] = str(commands) + os.pathsep + command_environment['PATH']
                result = subprocess.run(
                    ['bmforge', '--config', str(live_config), '--check'],
                    check=True, capture_output=True, text=True, cwd=root,
                    env=command_environment)
                self.assertIn('loaded 1 use case', result.stdout)
                upgrade.apply('uninstall')
                upgrade.apply('uninstall')
                self.assertFalse((destination / '.venv').exists())
                self.assertFalse(marker.exists())
                self.assertFalse(os.path.lexists(command))
                self.assertFalse(live_config.exists())
                self.assertEqual(configuration.read_bytes(), original_configuration)

                from bmforge.interface.Configuration import Configuration
                from bmforge.interface.DbMgr import DbMgr
                from bmforge.interface.UseCaseDb import UseCaseDb
                with DbMgr(**Configuration(configuration).database) as database:
                    self.assertEqual(len(UseCaseDb(database).load('bmforge').use_cases), 1)


if __name__ == '__main__':
    unittest.main()
