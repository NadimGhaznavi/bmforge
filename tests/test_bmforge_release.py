"""Verify BMForge's own scripts in an isolated project with a local remote."""

import json
import shutil
import sys
import unittest

import test_release_templates as fixtures
from skill_source import ROOT, copy_skill_source, manager


CONSTANTS = 'bmforge/constants/DBMForge.py'


class BMForgeReleaseTests(unittest.TestCase):
    def test_release_script_matches_configured_project_template(self):
        source = (ROOT / 'templates/project/scripts/new-release.sh').read_text()
        configured = source.replace('__PROJECT_NAME__', 'BMForge').replace('__PROJECT_SLUG__', 'bmforge')
        self.assertEqual((ROOT / 'scripts/new-release.sh').read_text(), configured)

    def setUp(self):
        fixture = self.fixture = fixtures.ReleaseTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        for name in ['scripts/new-release.sh', 'scripts/check-cmdb.py', 'scripts/install.sh',
                     'scripts/upgrade.sh', 'scripts/uninstall.sh', 'scripts/install.py', CONSTANTS,
                     'bmforge/__init__.py', 'bmforge/constants/__init__.py', 'CHANGELOG.md']:
            fixture.write(name, (ROOT / name).read_text())
        fixture.commit('Configure BMForge release files')
        before = (fixture.repo / 'CHANGELOG.md').read_text()
        metadata = fixtures.checker.validate((fixture.repo / CONSTANTS).read_text(), 'BMForge', CONSTANTS)
        major, minor, patch = map(int, metadata['VERSION'].split('-', 1)[0].split('+', 1)[0].split('.'))
        patch += 1
        while f'## [{major}.{minor}.{patch}]' in before:
            patch += 1
        self.version = f'{major}.{minor}.{patch}'
        self.next_branch = f'feat/maint-{major}.{minor}.{patch + 1}'

    def test_project_release_preserves_changelog_and_publishes_consistent_metadata(self):
        fixture, version = self.fixture, self.version
        before = (fixture.repo / 'CHANGELOG.md').read_text()
        fixture.assert_rejected((version, 'BMForge test release'), 'Missing release checkpoint')
        fixture.record_checkpoint()
        result = fixture.release(version, 'BMForge test release')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        values = fixtures.checker.validate((fixture.repo / CONSTANTS).read_text(), 'BMForge', CONSTANTS)
        self.assertEqual(values['VERSION'], version)
        self.assertEqual(values['CMDB_TYPE'], 'Application')
        self.assertEqual(values['CMDB_CODENAME'], 'BMForge test release')
        self.assertEqual(values['BASE_DIR'], '/opt/prod/bmforge')
        released = (fixture.repo / 'CHANGELOG.md').read_text()
        self.assertEqual(released.split('## [Unreleased]', 1)[0], before.split('## [Unreleased]', 1)[0])
        self.assertTrue(released.endswith(before.split('## [Unreleased]', 1)[1]))
        self.assertIn(f'## [{version}] - ', released)
        tip = fixture.git('rev-parse', 'HEAD')
        for ref in ['main', 'dev', 'origin/main', 'origin/dev', f'v{version}^{{commit}}']:
            self.assertEqual(fixture.git('rev-parse', ref), tip)
        self.assertEqual(fixture.git('cat-file', '-t', f'v{version}'), 'tag')
        self.assertEqual(fixture.git('branch', '--show-current'), self.next_branch)
        self.assertEqual(fixture.git('status', '--porcelain'), '')

    def test_release_installs_a_verifiable_entry_point_and_project_skill(self):
        fixture = self.fixture
        copy_skill_source(fixture.repo)
        fixture.commit('Package BMForge skills')
        fixture.record_checkpoint()
        result = fixture.release(self.version, 'Skill rehearsal')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        # Only the contents of the disposable remote reach the installation.
        source = fixture.root / 'published'
        fixture.command('git', 'clone', '-q', '-b', 'main', fixture.root / 'remote.git', source)
        installed = shutil.copytree(source / 'skills/bmforge', fixture.root / 'user/skills/bmforge')
        entry = installed / 'scripts/manage.py'
        tag = f'v{self.version}'
        report = fixture.command(sys.executable, '-B', entry, 'check-entry', '--source', source,
                                 '--revision', tag, '--installed', installed)
        tip = fixture.git('rev-parse', tag + '^{commit}')
        self.assertEqual(json.loads(report.stdout)['commit'], tip)
        self.assertTrue((installed / 'references/maintenance.md').is_file())
        self.assertTrue((installed / 'references/setup.md').is_file())

        fresh = fixture.root / 'fresh'
        fixture.command('git', 'init', '-q', fresh)
        fixture.command(sys.executable, '-B', entry, 'init', '--source', source,
                        '--project', fresh, '--name', 'Fresh')
        checkpoint = fresh / '.agents/skills/bmforge-checkpoint'
        pins = json.loads((fresh / manager.LOCK).read_text())['skills']
        self.assertEqual((fresh / 'requirements.txt').read_text(), 'bmuml==1.2.0\n')
        self.assertEqual(pins['bmforge-installation']['spec_version'], '0.6.0')
        self.assertEqual(pins['bmforge-checkpoint']['source_commit'], tip)
        self.assertEqual(pins['bmforge-checkpoint']['spec_version'], '0.2.0')
        self.assertEqual((checkpoint / 'references/specification.md').read_bytes(),
                         (ROOT / 'pages/component-checkpoint.md').read_bytes())
        self.assertIn('bmforge-checkpoint/SKILL.md', (fresh / 'AGENTS.md').read_text())
        self.assertIn('0.2.0', (fresh / 'docs/up/components/checkpoint.md').read_text())
        self.assertFalse((fresh / '.git/bmforge-release-checkpoint').exists())
        self.assertFalse((source / '.git/bmforge-release-checkpoint').exists())

        project = fixture.root / 'consumer'
        fixture.command('git', 'init', '-q', project)
        owner = project / 'AGENTS.md'
        owner.write_text('Local policy')
        fixture.command(sys.executable, '-B', entry, 'attach', '--source', source,
                        '--project', project, '--components', 'bmforge-up-docs,bmforge-testing')
        self.assertFalse((project / 'docs').exists())
        lock = json.loads((project / manager.LOCK).read_text())
        self.assertEqual(set(lock['skills']), {'bmforge-up-docs', 'bmforge-testing'})
        testing = project / '.agents/skills/bmforge-testing'
        self.assertEqual(lock['skills']['bmforge-testing']['source_commit'], tip)
        self.assertEqual((testing / 'assets/test').read_bytes(),
                         (ROOT / 'components/templates/testing/test.py').read_bytes())
        self.assertFalse((project / 'scripts/test').exists())
        pin = lock['skills']['bmforge-up-docs']
        self.assertEqual(pin['source_commit'], tip)
        self.assertEqual(pin['spec_version'], '0.10.0')
        for name in lock['skills']:
            self.assertEqual((project / '.agents/skills' / name / 'references/usdp.md').read_bytes(),
                             (ROOT / 'skills/bmforge/references/usdp.md').read_bytes())
        spec = project / '.agents/skills/bmforge-up-docs/references/specification.md'
        self.assertIn('## Release review', spec.read_text())

        def run(action, *args):
            return fixture.command(sys.executable, '-B', project / manager.MANAGER,
                                   action, '--project', project, *args).stdout

        run('docs')
        page = project / 'docs/up/components/up-docs.md'
        self.assertIn(pin['spec_version'], page.read_text())
        page.write_text('Local acceptance decision')
        run('docs')
        run('verify')
        self.assertIn('CURRENT bmforge-up-docs', run('check', '--source', source))

        # A subsequent revision is discoverable without updating the installed pin.
        before = manager.installed_bundle(project / '.agents')
        starter = 'skills/bmforge-up-docs/assets/up.md'
        (source / starter).write_text('Changed upstream starter')
        fixture.command('git', '-C', source, 'commit', '-qm', 'Revise starter', '--', starter)
        changes = run('check', '--source', source)
        self.assertIn('UPDATE AVAILABLE bmforge-up-docs', changes)
        self.assertIn(f'CHANGED INPUT {starter}: bmforge-up-docs', changes)
        self.assertEqual(manager.installed_bundle(project / '.agents'), before)
        self.assertEqual(page.read_text(), 'Local acceptance decision')
        self.assertEqual(owner.read_text(), 'Local policy')


if __name__ == '__main__':
    unittest.main()
