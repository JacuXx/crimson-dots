"""Pruebas de instalación en HOME/XDG temporales, sin una sesión gráfica."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='crimson-tests-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root/'home with spaces'
        self.home.mkdir()
        self.config = self.home/'configuration with spaces'
        self.data = self.home/'data with spaces'
        self.state = self.home/'state with spaces'
        self.bin = self.root/'bin'
        self.bin.mkdir()
        self.calls = self.root/'calls.txt'
        self.env = {**os.environ, 'HOME': str(self.home), 'XDG_CONFIG_HOME': str(self.config),
                    'XDG_DATA_HOME': str(self.data), 'XDG_STATE_HOME': str(self.state),
                    'PATH': str(self.bin)+os.pathsep+os.environ['PATH'], 'PYTHONDONTWRITEBYTECODE': '1',
                    'CRIMSON_TEST_CALLS': str(self.calls)}
        self.shell = self.root/'upstream shell'
        (self.shell/'modules/drawers').mkdir(parents=True)
        (self.shell/'assets').mkdir()
        (self.shell/'modules/bar/components').mkdir(parents=True)
        shutil.copy2(REPO/'tests/fixtures/StatusIcons.qml', self.shell/'modules/bar/components/StatusIcons.qml')
        (self.shell/'modules/background').mkdir()
        shutil.copy2(REPO/'tests/fixtures/Wallpaper.qml', self.shell/'modules/background/Wallpaper.qml')
        (self.shell/'shell.qml').write_text('import Quickshell\nShellRoot {}\n')
        shutil.copy2(REPO/'tests/fixtures/ContentWindow.qml', self.shell/'modules/drawers/ContentWindow.qml')
        self.stub('qsb', '''import pathlib,sys
pathlib.Path(sys.argv[sys.argv.index('-o')+1]).write_bytes(b'test-compiled-shader')
''')
        self.stub('Hyprland', '''import os
print('invalid config' if os.environ.get('CRIMSON_TEST_INVALID') else 'config ok')
''')
        for command in ['hyprctl', 'caelestia', 'qs', 'kitty', 'wofi', 'thunar', 'notify-send', 'gsettings']:
            self.stub(command, "raise SystemExit('No debe activarse ninguna app en las pruebas')\n")

    def stub(self, name, code):
        file = self.bin/name
        file.write_text('#!'+sys.executable+'\nimport os,sys\nfrom pathlib import Path\n'
                        "with Path(os.environ['CRIMSON_TEST_CALLS']).open('a') as f: f.write(Path(sys.argv[0]).name+'\\n')\n"+code)
        file.chmod(0o755)

    def run_installer(self, *args, success=True, skip=True):
        options = ['--shell-source', str(self.shell)]
        if skip:
            options.append('--skip-checks')
        result = subprocess.run([str(REPO/'install.sh'), *options, *args], env=self.env,
                                text=True, capture_output=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout+result.stderr)
        return result

    def run_uninstall(self, *args):
        result = subprocess.run([str(REPO/'uninstall.sh'), *args], env=self.env,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
        return result

    def write(self, relative, text):
        path = self.config/relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_dry_run_does_not_write_home(self):
        before = sorted(str(p.relative_to(self.home)) for p in self.home.rglob('*'))
        self.run_installer('--dry-run')
        self.assertEqual(before, sorted(str(p.relative_to(self.home)) for p in self.home.rglob('*')))
        self.assertFalse(self.calls.exists())

    def test_install_full_renders_xdg_paths_and_shader(self):
        self.run_installer('--mode', 'full', '--keyboard-layout', 'us')
        settings = json.loads((self.config/'caelestia/shell.json').read_text())
        self.assertEqual(settings['paths']['wallpaperDir'], str(self.data/'crimson-dots/wallpapers'))
        order = [entry['id'] for entry in settings['bar']['entries']]
        self.assertEqual(order.index('clock') + 1, order.index('statusIcons'))
        status = (self.config/'quickshell/caelestia/modules/bar/components/StatusIcons.qml').read_text()
        self.assertIn('crimsonBackground', status)
        main = (self.config/'hypr/hyprland.lua').read_text()
        self.assertIn('kb_layout = "us"', main)
        self.assertNotIn('@KEYBOARD_LAYOUT@', main)
        shader = self.config/'quickshell/caelestia/assets/crimson-surface.frag.qsb'
        self.assertEqual(shader.read_bytes(), b'test-compiled-shader')
        self.assertTrue((self.state/'crimson-dots/runtime/needs-init').exists())
        self.assertFalse(json.loads((self.config/'caelestia/minimal/wallpaper-motion.json').read_text())['enabled'])
        self.assertEqual(self.calls.read_text().splitlines(), ['qsb', 'qsb'])

    def test_uninstall_restores_files_and_keeps_later_edits(self):
        original = self.write('hypr/hyprland.lua', '-- previous personal config\n')
        cli = self.write('caelestia/cli.json', '{"custom": 123}\n')
        self.run_installer('--mode', 'full')
        original.write_text('-- changed after install\n')
        self.run_uninstall()
        self.assertEqual(original.read_text(), '-- previous personal config\n')
        self.assertEqual(cli.read_text(), '{"custom": 123}\n')
        self.assertFalse((self.config/'quickshell/caelestia').exists())
        snapshots = list((self.state/'crimson-dots/uninstall-snapshots').glob('*/manifest.json'))
        self.assertEqual(len(snapshots), 1)
        mapping = json.loads(snapshots[0].read_text())
        saved = next(Path(x['saved']) for x in mapping if x['target'] == str(original))
        self.assertEqual(saved.read_text(), '-- changed after install\n')

    def test_overlay_is_repeatable_and_latest_restore_is_correct(self):
        main = self.write('hypr/hyprland.lua', '-- keep this\n')
        self.run_installer()
        first = main.read_text()
        self.assertTrue(first.startswith('-- keep this'))
        self.run_installer()
        self.assertEqual(main.read_text().count('-- BEGIN CRIMSON DOTS'), 1)
        self.run_uninstall()
        self.assertEqual(main.read_text(), first)
        self.run_uninstall()
        self.assertEqual(main.read_text(), '-- keep this\n')

    def test_incompatible_patch_stops_before_writing(self):
        main = self.write('hypr/hyprland.lua', '-- untouched\n')
        (self.shell/'modules/drawers/ContentWindow.qml').write_text('Item {}\n')
        result = self.run_installer(success=False)
        self.assertIn('no coincide', result.stderr)
        self.assertEqual(main.read_text(), '-- untouched\n')
        self.assertFalse(self.state.exists())

    def test_invalid_hyprland_config_rolls_back(self):
        main = self.write('hypr/hyprland.lua', '-- previous\n')
        self.env['CRIMSON_TEST_INVALID'] = '1'
        result = self.run_installer('--mode', 'full', success=False, skip=False)
        self.assertIn('validación', result.stderr)
        self.assertEqual(main.read_text(), '-- previous\n')
        self.assertFalse((self.config/'caelestia/minimal').exists())
        statuses = [json.loads(p.read_text())['status'] for p in (self.state/'crimson-dots/backups').glob('*/manifest.json')]
        self.assertEqual(statuses, ['rolled-back'])
        self.assertNotIn('hyprctl', self.calls.read_text())

    def test_symlink_file_is_preserved_and_restored(self):
        source = self.root/'original.lua'
        source.write_text('-- symlink source\n')
        main = self.config/'hypr/hyprland.lua'
        main.parent.mkdir(parents=True)
        main.symlink_to(source)
        self.run_installer()
        self.assertFalse(main.is_symlink())
        self.assertEqual(source.read_text(), '-- symlink source\n')
        self.run_uninstall()
        self.assertTrue(main.is_symlink())
        self.assertEqual(main.resolve(), source)

    def test_symlink_parent_is_rejected(self):
        external = self.root/'external'
        external.mkdir()
        self.config.mkdir()
        (self.config/'caelestia').symlink_to(external)
        self.run_installer('--mode', 'full', success=False)
        self.assertFalse(list(external.iterdir()))
        self.assertFalse(self.state.exists())

    def test_import_wallpaper_does_not_copy_its_name_to_runtime(self):
        wallpaper = self.root/'local wall.png'
        wallpaper.write_bytes(b'local-image')
        self.run_installer('--wallpaper', str(wallpaper))
        settings = json.loads((self.state/'crimson-dots/runtime/settings.json').read_text())
        self.assertEqual(settings['wallpaper'], 'custom.png')
        self.assertEqual((self.data/'crimson-dots/wallpapers/custom.png').read_bytes(), b'local-image')

    def test_wallpaper_animation_is_optional(self):
        self.run_installer('--animated-wallpaper')
        motion = json.loads((self.config/'caelestia/minimal/wallpaper-motion.json').read_text())
        self.assertTrue(motion['enabled'])
        qml = (self.config/'quickshell/caelestia/modules/background/Wallpaper.qml').read_text()
        self.assertIn('motionPaused', qml)
        self.assertTrue((self.config/'quickshell/caelestia/assets/wallpaper-motion.frag.qsb').exists())

    def test_wallpaper_animation_can_be_toggled_without_session(self):
        script = REPO/'config/caelestia/minimal/wallpaper_motion.py'
        for action, expected in [('on', True), ('off', False), ('toggle', True)]:
            result = subprocess.run([sys.executable, str(script), action], env=self.env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            settings = json.loads((self.config/'caelestia/minimal/wallpaper-motion.json').read_text())
            self.assertEqual(settings['enabled'], expected)
        self.assertFalse(self.calls.exists())

    def test_uninstall_rejects_path_traversal(self):
        result = subprocess.run([str(REPO/'uninstall.sh'), '--backup', '../outside'], env=self.env,
                                text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('no válido', result.stderr)


if __name__ == '__main__':
    unittest.main()
