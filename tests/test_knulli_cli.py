"""Saved host CLI boundary; SSH fixture cannot establish VM compatibility."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class KnulliCliTests(unittest.TestCase):
    def test_scarab_session_returns_game_failure_and_restores_vm_frontend(self):
        root = Path('/userdata/roms/ports/sh3/runs')
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as temporary:
            run = Path(temporary)
            commands = run / 'bin'
            commands.mkdir()
            for name, body in {
                'systemctl': 'printf "%s\\n" "$*" >> "$FRONTEND_LOG"',
                'scarab-run': 'printf "original userland game failed\\n"; exit 7',
            }.items():
                path = commands / name
                path.write_text('#!/bin/sh\n' + body + '\n')
                path.chmod(0o755)
            result = subprocess.run(['bash', str(REPO / 'scripts/device/knulli-scarab-session.sh'),
                                     str(run), 'fixture-scarab'],
                env={**os.environ, 'PATH': str(commands) + ':' + os.environ['PATH'],
                     'FRONTEND_LOG': str(run / 'frontend.txt')}, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 7, result.stderr)
            self.assertEqual((run / 'frontend.txt').read_text().splitlines(),
                             ['stop emulationstation.service', 'start emulationstation.service'])
            self.assertIn(b'original userland game failed', result.stdout)
            self.assertEqual((run / 'scarab-exit-status.txt').read_text(), '7\n')

    def test_vm_graphics_bundle_keeps_target_libc_and_contains_provider_identity(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / 'graphics.tar.gz'
            result = subprocess.run(['python3', str(REPO / 'scripts/build/knulli-vm-graphics.py'),
                                     str(bundle)], capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            import tarfile
            with tarfile.open(bundle) as archive:
                names = archive.getnames()
                self.assertIn('libSDL2-2.0.so.0', names)
                self.assertIn('swrast_dri.so', names)
                self.assertNotIn('libc.so.6', names)
                self.assertNotIn('libm.so.6', names)
                self.assertNotIn('ld-linux-aarch64.so.1', names)
                identity = json.load(archive.extractfile('manifest.json'))
                self.assertTrue(identity['vm_only'])
                self.assertIn('libSDL2-2.0.so.0', identity['sha256'])

    def test_scarab_vm_audio_uses_hda_without_changing_firmware_default(self):
        root = Path('/userdata/roms/ports/sh3/runs')
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as temporary:
            run = Path(temporary)
            commands = run / 'bin'
            commands.mkdir()
            for name, body in {
                'systemctl': 'exit 0',
                'scarab-run': 'for arg in "$@"; do case "$arg" in ALSA_CONFIG_PATH=*) '
                              'cat "${arg#ALSA_CONFIG_PATH=}"; exit $? ;; esac; done; exit 8',
            }.items():
                path = commands / name
                path.write_text('#!/bin/sh\n' + body + '\n')
                path.chmod(0o755)
            result = subprocess.run(['bash', str(REPO / 'scripts/device/knulli-scarab-session.sh'),
                                     str(run), 'fixture-audio'],
                env={**os.environ, 'PATH': str(commands) + ':' + os.environ['PATH']},
                capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('pcm.!default', result.stdout)
            self.assertIn('card 0', result.stdout)
            self.assertIn('device 0', result.stdout)

    def test_device_input_reaches_x11_and_collects_display(self):
        # Device-script boundary runs in disposable Linux ARM64 test container.
        root = Path('/userdata/roms/ports/sh3/runs')
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as temporary:
            run = Path(temporary)
            commands = run / 'bin'
            commands.mkdir()
            for name, body in {
                'xdotool': 'printf "%s\\n" "$*" >> "$INPUT_LOG"',
                'import': 'printf "display fixture" > "$3"',
            }.items():
                path = commands / name
                path.write_text('#!/bin/sh\n' + body + '\n')
                path.chmod(0o755)
            result = subprocess.run(['bash', str(REPO / 'scripts/device/knulli.sh'),
                                     'input', str(run), 'Return'],
                env={**os.environ, 'PATH': str(commands) + ':' + os.environ['PATH'],
                     'INPUT_LOG': str(run / 'input.txt')}, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0, (run / 'evidence/stderr.txt').read_text())
            self.assertEqual((run / 'input.txt').read_text().splitlines(),
                             ['keydown Return', 'keyup Return'])
            self.assertEqual((run / 'evidence/display.png').read_text(), 'display fixture')
            Path(str(run) + '.evidence.tar.gz').unlink()

    def test_device_walk_holds_key_for_requested_interval(self):
        root = Path('/userdata/roms/ports/sh3/runs')
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as temporary:
            run = Path(temporary)
            commands = run / 'bin'
            commands.mkdir()
            (commands / 'xdotool').write_text('#!/usr/bin/env python3\n'
                'import os,time\nwith open(os.environ["INPUT_LOG"], "a") as f: '
                'f.write(str(time.monotonic()) + "\\n")\n')
            (commands / 'import').write_text('#!/bin/sh\nprintf "image" > "$3"\n')
            for path in commands.iterdir():
                path.chmod(0o755)
            result = subprocess.run(['bash', str(REPO / 'scripts/device/knulli.sh'),
                                     'input', str(run), 'w', '1000'],
                env={**os.environ, 'PATH': str(commands) + ':' + os.environ['PATH'],
                     'INPUT_LOG': str(run / 'input.txt')}, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0)
            down, up = map(float, (run / 'input.txt').read_text().splitlines())
            self.assertGreaterEqual(up - down, 0.9)
            Path(str(run) + '.evidence.tar.gz').unlink()

    def test_install_requires_review_before_any_connection(self):
        result = subprocess.run(['python3', str(REPO / 'scripts/host/knulli.py'),
                                 'install', '--package', '/missing.zip'],
                                capture_output=True, text=True)
        self.assertIn('install requires --reviewed-helpers', result.stderr)

    def test_launch_requires_review_before_any_connection(self):
        result = subprocess.run(['python3', str(REPO / 'scripts/host/knulli.py'), 'launch'],
                                capture_output=True, text=True)
        self.assertIn('launch requires --reviewed-helpers', result.stderr)

    def test_scarab_launch_requires_review_and_vm_graphics_before_connection(self):
        result = subprocess.run(['python3', str(REPO / 'scripts/host/knulli.py'),
                                 'launch', '--original-scarab'], capture_output=True, text=True)
        self.assertIn('launch requires --reviewed-helpers', result.stderr)
        result = subprocess.run(['python3', str(REPO / 'scripts/host/knulli.py'),
                                 'launch', '--original-scarab', '--reviewed-helpers', '/review'],
                                capture_output=True, text=True)
        self.assertIn('--original-scarab requires --vm-graphics', result.stderr)

    def test_key_only_failed_deployment_still_collects_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ('scripts/host/knulli.py', 'scripts/host/r36s.py',
                         'scripts/device/knulli.sh', 'scripts/device/inventory.sh',
                         'scripts/device/release.py', '.gitignore'):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                if (REPO / name).exists():
                    shutil.copyfile(REPO / name, target)
            shutil.copyfile(REPO / 'scripts/device/knulli-scarab-session.sh',
                            root / 'scripts/device/knulli-scarab-session.sh')
            key = root / 'private key'
            key.write_text('fixture key, never log contents')
            (root / '.env').write_text(
                'R36S_TARGET=knulliutm\nR36S_PORT=sh3\nR36S_HOST=knulli@fixture.invalid\n'
                'R36S_SSH_PORT=22235\nR36S_SSH_KEY="' + str(key) + '"\n')
            commands = root / 'bin'
            commands.mkdir()
            for name in ('ssh', 'scp'):
                path = commands / name
                path.write_text('''#!/usr/bin/env python3
import json, os, sys
with open(os.environ['CONNECTION_LOG'], 'a') as log:
    log.write(json.dumps(sys.argv) + '\\n')
sys.exit(42)
''')
                path.chmod(0o755)
            git = commands / 'git'
            git.write_text('#!/bin/sh\nexit 0\n')
            git.chmod(0o755)
            result = subprocess.run(['python3', str(root / 'scripts/host/knulli.py'), 'inventory'],
                env={**os.environ, 'PATH': str(commands) + ':' + os.environ['PATH'],
                     'CONNECTION_LOG': str(root / 'connections.jsonl')},
                capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            run, = (root / 'r36s-dumps/sh3').iterdir()
            status = json.loads((run / 'status.json').read_text())
            self.assertEqual((status['target'], status['execution'], status['collection']),
                             ('knulliutm', 42, 42))
            connections = [json.loads(line) for line in (root / 'connections.jsonl').read_text().splitlines()]
            self.assertEqual(len(connections), 2)
            for argv in connections:
                self.assertIn(str(key), argv)
                self.assertIn('BatchMode=yes', argv)
                self.assertIn('IdentitiesOnly=yes', argv)
                self.assertIn('22235', argv)
            self.assertIn('.evidence.tar.gz', connections[-1][-2])
            self.assertNotIn(str(key), ''.join(p.read_text() for p in run.glob('*.txt')))


if __name__ == '__main__':
    unittest.main()
