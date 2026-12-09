"""Release installation through saved deployment CLI; no hardware claim."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tarfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[1]


class ReleaseInstallTests(unittest.TestCase):
    def test_trial_evidence_keeps_logs_without_copying_original_game_assets(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = Path(temporary) / 'run'
            assets = run / 'payload/asset-upload'
            assets.mkdir(parents=True)
            (assets / 'sh3.exe').write_bytes(b'owner executable')
            (run / 'execution-status.txt').write_text('0\n')
            result = subprocess.run(['bash', str(REPO / 'scripts/device/archive-evidence.sh'), str(run)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with tarfile.open(str(run) + '.evidence.tar.gz') as archive:
                names = archive.getnames()
                self.assertIn('./execution-status.txt', names)
                self.assertFalse(any('asset-upload' in name for name in names))
            self.assertEqual((assets / 'sh3.exe').read_bytes(), b'owner executable')

    def test_smoke_uses_alternate_game_files_without_replacing_installed_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / 'ports/sh3'
            (root / 'runtime').mkdir(parents=True)
            (root / 'runtime/sh3').write_bytes(b'native fixture')
            (root / 'gamedata').mkdir()
            (root / 'gamedata/sh3.exe').write_bytes(b'installed executable')
            alternate = base / 'alternate source'
            (alternate / 'data').mkdir(parents=True)
            (alternate / 'sh3.exe').write_bytes(b'different executable')
            (root.parent / 'Silent Hill 3.sh').write_text(
                '#!/bin/bash\nmkdir -p "$SH3_PORT_ROOT/runs/$SH3_RUN_ID"\n'
                'printf "0\\n" > "$SH3_PORT_ROOT/runs/$SH3_RUN_ID/exit-status.txt"\n'
                'cat "${SH3_DATA_DIR:-$SH3_PORT_ROOT/gamedata}/sh3.exe"\n')
            commands = base / 'bin'
            commands.mkdir()
            for name, script in {'ldd': 'exit 0', 'pgrep': 'exit 1',
                                 'systemctl': 'exit 0', 'sudo': 'shift; exec "$@"'}.items():
                path = commands / name
                path.write_text('#!/bin/sh\n' + script + '\n')
                path.chmod(0o755)
            result = subprocess.run(['python3', str(REPO / 'scripts/device/release.py'),
                                     'smoke', str(root), 'alternate-test', str(alternate)],
                                    env={**os.environ, 'PATH': str(commands) + ':' + os.environ['PATH']},
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((root / 'runs/alternate-test/launch.stdout.txt').read_text(), 'different executable')
            report = json.loads((root / 'runs/alternate-test/smoke-result.json').read_text())
            self.assertEqual(report['exe_sha256'], hashlib.sha256(b'different executable').hexdigest())
            self.assertTrue(report['exe_preserved'])
            self.assertEqual((root / 'gamedata/sh3.exe').read_bytes(), b'installed executable')
            self.assertEqual((alternate / 'sh3.exe').read_bytes(), b'different executable')

    def test_frontend_menu_launches_install_from_separate_storage_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary).resolve()
            root = base / 'roms2/ports/sh3'
            root.mkdir(parents=True)
            (root.parent / 'Silent Hill 3.sh').write_text('#!/bin/bash\n# SH3 project play menu;\nprintf "%s" "$SH3_PORT_ROOT"\n')
            frontend = base / 'roms/ports'
            frontend.mkdir(parents=True)
            result = subprocess.run(['python3', str(REPO / 'scripts/device/release.py'),
                                     'menu', str(root), 'release-test', str(frontend)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            launched = subprocess.run(['bash', str(frontend / 'Silent Hill 3.sh')], capture_output=True, text=True)
            self.assertEqual(launched.returncode, 0, launched.stderr)
            self.assertEqual(launched.stdout, str(root))

    def test_asset_upload_refuses_existing_data_before_moving_any_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'ports/sh3'
            (root / 'gamedata/data').mkdir(parents=True)
            (root / 'gamedata/data/original.bin').write_bytes(b'existing original')
            source = Path(temporary) / 'upload'
            (source / 'data').mkdir(parents=True)
            (source / 'sh3.exe').write_bytes(b'new executable')
            result = subprocess.run(['python3', str(REPO / 'scripts/device/release.py'),
                                     'assets', str(root), 'release-test', str(source)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
            self.assertFalse((root / 'gamedata/sh3.exe').exists())
            self.assertEqual((root / 'gamedata/data/original.bin').read_bytes(), b'existing original')
            self.assertEqual((source / 'sh3.exe').read_bytes(), b'new executable')

    def test_release_update_keeps_game_data_saves_and_prior_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'ports/sh3'
            keep = {'state/savedata/data.001': b'player progress',
                    'state/savedata/key.ini': b'player controls',
                    'gamedata/sh3.exe': b'owner executable',
                    'gamedata/data/original.bin': b'original asset',
                    'runs/old/stderr.txt': b'prior evidence'}
            for name, value in keep.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(value)
            protected = {name: ((root / name).stat().st_ino,
                                (root / name).stat().st_mtime_ns,
                                (root / name).stat().st_ctime_ns)
                         for name in keep if not name.startswith('runs/')}
            diagnostic = b'#!/bin/bash\n# SH3 project game menu; test entry\n'
            (root.parent / 'Silent Hill 3 Game.sh').write_bytes(diagnostic)
            foreign = b'#!/bin/bash\n# User-owned performance entry\n'
            (root.parent / 'Silent Hill 3 Performance.sh').write_bytes(foreign)
            archive = Path(temporary) / 'release.zip'
            binary = bytearray(20)
            binary[:6] = b'\x7fELF\x02\x01'
            binary[18:20] = (183).to_bytes(2, 'little')
            with zipfile.ZipFile(archive, 'w') as package:
                package.writestr('Silent Hill 3.sh', '#!/bin/bash\n# SH3 project play menu;\n')
                package.writestr('sh3/runtime/sh3', binary)
                package.writestr('sh3/release.json', json.dumps({
                    'binary_sha256': hashlib.sha256(binary).hexdigest()}))
            result = subprocess.run(['python3', str(REPO / 'scripts/device/release.py'),
                                     'install', str(root), 'release-test', str(archive)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for name, value in keep.items():
                self.assertEqual((root / name).read_bytes(), value, name)
            for name, identity in protected.items():
                current = (root / name).stat()
                self.assertEqual((current.st_ino, current.st_mtime_ns, current.st_ctime_ns), identity, name)
            preservation = json.loads((root / 'runs/release-test/release-preservation.json').read_text())
            self.assertTrue(preservation['unchanged'])
            self.assertEqual(set(preservation['before']), set(protected))
            self.assertEqual(preservation['before'], preservation['after'])
            self.assertEqual(preservation['before']['gamedata/sh3.exe']['sha256'],
                             hashlib.sha256(b'owner executable').hexdigest())
            self.assertEqual((root / 'runtime/sh3').read_bytes(), binary)
            self.assertTrue((root / 'runtime/sh3').stat().st_mode & 0o111)
            self.assertTrue((root.parent / 'Silent Hill 3.sh').is_file())
            self.assertFalse((root.parent / 'Silent Hill 3 Game.sh').exists())
            self.assertEqual((root / 'runs/release-test/previous-release/Silent Hill 3 Game.sh').read_bytes(),
                             diagnostic)
            self.assertEqual((root.parent / 'Silent Hill 3 Performance.sh').read_bytes(), foreign)


if __name__ == '__main__':
    unittest.main()
