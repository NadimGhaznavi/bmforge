"""Opt-in offline installation lifecycle with real pinned packages and MariaDB."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from browser_installation import copy_checkout, installer

ENABLED = bool(os.environ.get('BMFORGE_TEST_CONFIG') and os.environ.get('BMFORGE_TEST_WHEELS'))


@unittest.skipUnless(ENABLED, 'Provide an isolated BMFORGE_TEST_CONFIG and offline BMFORGE_TEST_WHEELS')
class BrowserLifecycleTests(unittest.TestCase):
    def test_real_install_upgrade_failure_and_uninstall_preserve_model(self):
        from bmforge.interface.Configuration import Configuration
        from bmforge.interface.DbMgr import DbMgr
        from bmforge.interface.UseCaseDb import UseCaseDb

        def snapshot():
            with DbMgr(**Configuration(configuration).database) as database:
                return UseCaseDb(database).load('bmforge')

        configuration = Path(os.environ['BMFORGE_TEST_CONFIG']).resolve()
        original_model = snapshot()
        wheels = str(Path(os.environ['BMFORGE_TEST_WHEELS']).resolve())
        with TemporaryDirectory(prefix='bmforge-browser-lifecycle-') as temporary:
            root = Path(temporary)
            checkout, destination = root / 'checkout', root / 'installed browser'
            commands = root / 'commands with spaces'
            command = commands / 'bmforge'
            copy_checkout(checkout)
            desktop = checkout / 'bmforge/constants/DDesktop.py'
            original_desktop = desktop.read_text()
            retired = checkout / 'bmforge/ui/vendor'
            self.assertFalse(any(retired.glob('*')))
            retired.mkdir(exist_ok=True)
            for name in ('mermaid.min.js', 'mermaid-LICENSE', 'README.md'):
                (retired / name).write_text('Obsolete managed asset')
            environment = {'PIP_NO_INDEX': '1', 'PIP_FIND_LINKS': wheels,
                           'PIP_DISABLE_PIP_VERSION_CHECK': '1'}
            with patch.dict(os.environ, environment):
                operation = installer.Installation(checkout, destination=destination, configuration=configuration,
                                                   command_directory=commands)
                missing = original_desktop.replace('/opt/prod/bmuml', str(root / 'missing-bmuml'))
                desktop.write_text(missing)
                for preview in (True, False):
                    with self.assertRaisesRegex(ValueError, 'missing-bmuml/.deployment-version'):
                        operation.apply('install', check=preview)
                    self.assertFalse(destination.exists())
                    self.assertFalse(commands.exists())
                desktop.write_text(original_desktop)
                operation.apply('install', check=True)
                self.assertFalse(destination.exists())
                self.assertFalse(commands.exists())
                operation.apply('install')
                self.assertTrue(command.is_symlink())
                self.assertEqual(command.readlink(), destination / 'scripts/bmforge')
                self.assertTrue(os.access(command, os.X_OK))
                operation.apply('install')
                installed_vendor = destination / 'bmforge/ui/vendor'
                self.assertTrue((installed_vendor / 'mermaid.min.js').is_file())
                for asset in retired.iterdir():
                    asset.unlink()
                marker = destination / installer.VERSION_MARKER
                original_version = marker.read_text()
                live_config = destination / 'conf/bmforge.json'
                original_configuration = live_config.read_bytes()
                desktop.write_text(missing)
                with self.assertRaisesRegex(ValueError, 'missing-bmuml/.deployment-version'):
                    operation.apply('upgrade')
                self.assertEqual((destination / 'bmforge/constants/DDesktop.py').read_text(), original_desktop)
                self.assertEqual(marker.read_text(), original_version)
                desktop.write_text(original_desktop)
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
                self.assertFalse(installed_vendor.exists())
                files = json.loads((destination / installer.MANIFEST).read_text())['files']
                self.assertFalse(any('mermaid' in f or 'bmuml' in f for f in files))
                self.assertEqual(live_config.read_bytes(), original_configuration)

                hidden = checkout.with_name('checkout-unavailable')
                checkout.rename(hidden)
                command_environment = installer.Installation.python_environment()
                command_environment['PATH'] = str(commands) + os.pathsep + command_environment['PATH']
                result = subprocess.run(
                    ['bmforge', '--config', str(live_config), '--check'],
                    check=True, capture_output=True, text=True, cwd=root,
                    env=command_environment)
                self.assertIn(f'loaded {len(original_model.use_cases)} use case', result.stdout)
                (destination / 'bmforge/constants/DDesktop.py').write_text(missing)
                failure = subprocess.run(result.args, capture_output=True, text=True, cwd=root,
                                         env=command_environment)
                self.assertEqual(failure.returncode, 1)
                self.assertIn('missing-bmuml/.deployment-version', failure.stderr)
                upgrade.apply('uninstall')
                upgrade.apply('uninstall')
                self.assertFalse((destination / '.venv').exists())
                self.assertFalse(marker.exists())
                self.assertFalse(os.path.lexists(command))
                self.assertFalse(live_config.exists())
                self.assertEqual(configuration.read_bytes(), original_configuration)

                self.assertEqual(snapshot(), original_model)


if __name__ == '__main__':
    unittest.main()
