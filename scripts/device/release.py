#!/usr/bin/env python3
"""Install player release without clearing assets, progress, or earlier runs."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import shlex
import stat
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET


def digest(path):
    with path.open('rb') as stream:
        value = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
        return value.hexdigest()


def player_file_identity(root):
    files = {}
    executable = root / 'gamedata/sh3.exe'
    for source in (executable, root / 'gamedata/data', root / 'state'):
        paths = source.rglob('*') if source.is_dir() and not source.is_symlink() else [source]
        for path in sorted(paths):
            if not path.is_file() and not path.is_symlink():
                continue
            info = path.lstat()
            row = {name: getattr(info, 'st_' + name)
                   for name in ('dev', 'ino', 'size', 'mtime_ns', 'ctime_ns')}
            if path.is_symlink():
                row['link'] = os.readlink(path)
            if path == executable:
                row['sha256'] = digest(path)
            files[str(path.relative_to(root))] = row
    return files


def install(root, run, archive, virtual=False):
    if subprocess.run(['pgrep', '-x', 'sh3'], capture_output=True).returncode != 1:
        raise ValueError('Existing game process preserved; exit before updating')
    evidence = root / 'runs' / run
    evidence.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as package:
        files = {}
        for entry in package.infolist():
            path = PurePosixPath(entry.filename)
            if (path.is_absolute() or '..' in path.parts or
                    stat.S_ISLNK(entry.external_attr >> 16) or
                    str(path) in files or
                    not (str(path) == 'Silent Hill 3.sh' or path.parts[:1] == ('sh3',))):
                raise ValueError('Unsafe release member: ' + entry.filename)
            if entry.is_dir():
                continue
            if path.parts[:2] in (('sh3', 'state'), ('sh3', 'runs')) or (
                    path.parts[:2] == ('sh3', 'gamedata') and str(path) != 'sh3/gamedata/README.txt'):
                raise ValueError('Release contains private player data')
            target = root.parent.joinpath(*path.parts)
            if target.resolve() != target.absolute():
                raise ValueError('Installation would traverse symlink: ' + str(path))
            files[str(path)] = (target, package.read(entry))
    binary = files['sh3/runtime/sh3'][1]
    release = json.loads(files['sh3/release.json'][1])
    if (binary[:6] != b'\x7fELF\x02\x01' or int.from_bytes(binary[18:20], 'little') != 183 or
            hashlib.sha256(binary).hexdigest() != release['binary_sha256']):
        raise ValueError('Release native binary identity failed')
    menu = root.parent / 'Silent Hill 3.sh'
    if menu.exists() and '# SH3 project play menu;' not in menu.read_text():
        raise ValueError('Foreign menu preserved')
    if virtual:
        target, content = files['Silent Hill 3.sh']
        content = content.replace(b' SH3_PERFORMANCE_GOVERNORS=cpu,gpu,dmc', b'')
        files['Silent Hill 3.sh'] = (target, content)
    preservation_path = evidence / 'release-preservation.json'
    preservation = {'before': player_file_identity(root), 'after': None, 'unchanged': None}
    preservation_path.write_text(json.dumps(preservation, indent=2) + '\n')
    for name, (target, content) in files.items():
        if target.is_file() and target.read_bytes() != content:
            backup = evidence / 'previous-release' / name
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, backup)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + '.release-new')
        with temporary.open('xb') as stream:
            stream.write(content)
        temporary.chmod(0o755 if name.endswith('.sh') or name == 'sh3/runtime/sh3' else 0o644)
        temporary.replace(target)
    (root / 'runtime/.sh3-runtime-owned').touch()
    (root / 'preflight').mkdir(exist_ok=True)
    (root / 'preflight/.sh3-preflight-owned').touch()
    preservation['after'] = player_file_identity(root)
    preservation['unchanged'] = preservation['before'] == preservation['after']
    preservation_path.write_text(json.dumps(preservation, indent=2) + '\n')
    if not preservation['unchanged']:
        raise ValueError('Player files changed during install; inspect release-preservation.json')
    retired = []
    for name, marker in [('Silent Hill 3 Game.sh', b'# SH3 project game menu;'),
                         ('Silent Hill 3 Performance.sh', b'# SH3 project performance menu;')]:
        candidate = root.parent / name
        if candidate.is_symlink() or not candidate.is_file():
            continue
        if not any(line.startswith(marker) for line in candidate.read_bytes().splitlines()[:3]):
            continue
        backup = evidence / 'previous-release' / name
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(candidate, backup)
        candidate.unlink()
        retired.append(name)
    result = {'status': 'installed', 'virtual_profile': virtual,
              'runtime_sha256': digest(root / 'runtime/sh3'), 'files': sorted(files),
              'retired_menu_entries': retired}
    (evidence / 'release-install.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


def smoke(root, run, data_dir=None):
    evidence = root / 'runs' / run
    evidence.mkdir(parents=True, exist_ok=True)
    executable = (data_dir or root / 'gamedata') / 'sh3.exe'
    exe_sha256 = digest(executable)
    env = {k: v for k, v in os.environ.items() if not k.startswith('SH3_')}
    if data_dir is not None:
        env['SH3_DATA_DIR'] = str(data_dir.resolve())
    env.update(SH3_PORT_ROOT=str(root), SH3_RUN_ID=run + '-launch',
               SH3_DIAGNOSTICS='1', SH3_SESSION_ISOLATED='1', SH3_SERVICE_WAIT='1',
               SH3_PREFLIGHT_HEADLESS='1', SH3_DIRECT_PLAY='1', SH3_FPS_LIMIT='30',
               SH3_INTERNAL_RESOLUTION='320x240', SH3_GL_BACKEND='gles', SH3_SHOW='1',
               SH3_QUIT_AFTER='120', SH3_STATS='1', SH3_SHOT_EVERY='120',
               SH3_SHOT=str(root / 'runs' / (run + '-launch') / 'shots'),
               SH3_PEEK='72D2C0,8984E0,8984E8,898660,72C7F0,72C7F4,BCC630',
               SH3_KEYS='3:Return+0.4,8:Return+0.4,14:Return+0.4,20:Return+0.4,26:Return+0.4,32:Return+0.4,45:W+3,50:E+1')
    privilege = [] if os.geteuid() == 0 else ['sudo', '-n']
    with (evidence / 'dependency-closure.txt').open('w') as stream:
        closure = subprocess.run(['ldd', str(root / 'runtime/sh3')], stdout=stream, stderr=subprocess.STDOUT)
    if closure.returncode or 'not found' in (evidence / 'dependency-closure.txt').read_text():
        raise ValueError('Native dependencies unresolved')
    menu = root.parent / 'Silent Hill 3.sh'
    frontend = evidence / 'frontend-menu.txt'
    if frontend.is_file():
        menu = Path(frontend.read_text().strip())
    try:
        result = subprocess.run(['bash', str(menu)],
                                env=env, capture_output=True, text=True, timeout=240)
        (evidence / 'launch.stdout.txt').write_text(result.stdout)
        (evidence / 'launch.stderr.txt').write_text(result.stderr)
    finally:
        if subprocess.run([*privilege, 'systemctl', 'is-active', '--quiet', 'sh3-r36s-game.service']).returncode == 0:
            subprocess.run([*privilege, 'systemctl', 'stop', 'sh3-r36s-game.service'], timeout=50)
    native_exit = root / 'runs' / (run + '-launch') / 'exit-status.txt'
    frontend = subprocess.run(['systemctl', 'is-active', '--quiet', 'emulationstation.service']).returncode == 0
    leftover = subprocess.run(['pgrep', '-x', 'sh3'], capture_output=True).returncode != 1
    report = {'launcher_exit': result.returncode, 'native_exit': native_exit.read_text().strip() if native_exit.exists() else None,
              'frontend_restored': frontend, 'game_process_left': leftover,
              'exe_sha256': exe_sha256, 'exe_preserved': digest(executable) == exe_sha256,
              'runtime_sha256': digest(root / 'runtime/sh3')}
    (evidence / 'smoke-result.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    return 0 if result.returncode == 0 and report['native_exit'] == '0' and frontend and not leftover and report['exe_preserved'] else 3


def frontend_menu(root, run, directory):
    directory = directory.resolve()
    source = root.parent / 'Silent Hill 3.sh'
    target = directory / source.name
    if directory != root.parent:
        if target.is_symlink() or (target.exists() and '# SH3 project VM menu;' not in target.read_text()):
            raise ValueError('Foreign frontend menu preserved')
        directory.mkdir(parents=True, exist_ok=True)
        target.write_text('#!/bin/bash\n# SH3 project VM menu; separate player storage.\n'
                          'export SH3_PORT_ROOT=' + shlex.quote(str(root)) + '\n'
                          'exec bash ' + shlex.quote(str(source)) + '\n')
        target.chmod(0o755)
    evidence = root / 'runs' / run
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / 'frontend-menu.txt').write_text(str(target) + '\n')
    print('Frontend menu:', target)


def main():
    action, directory, run, *options = sys.argv[1:]
    if not re.fullmatch(r'[A-Za-z0-9_-]+', run):
        raise ValueError('Invalid run ID')
    root = Path(directory).resolve()
    if action == 'install':
        install(root, run, Path(options[0]), '--virtual' in options)
        if '--virtual' in options:
            config = Path('/etc/emulationstation/es_systems.cfg')
            systems = ET.parse(config).getroot()
            for system in systems.findall('system'):
                if system.findtext('name') == 'ports':
                    frontend_menu(root, run, Path(system.findtext('path')))
                    break
        return 0
    if action == 'menu':
        frontend_menu(root, run, Path(options[0]))
        return 0
    if action == 'smoke':
        return smoke(root, run, Path(options[0]) if options else None)
    if action == 'assets':
        source = Path(options[0])
        target = root / 'gamedata'
        target.mkdir(exist_ok=True)
        for name in ('sh3.exe', 'data'):
            if (target / name).exists() or (target / name).is_symlink():
                raise ValueError('Existing game data preserved; omit --upload-game-data')
            if not (source / name).exists():
                raise ValueError('Uploaded game data incomplete')
        for name in ('sh3.exe', 'data'):
            (source / name).replace(target / name)
        print('Owner game data installed; host originals preserved.')
        return 0
    raise ValueError('Unknown release action')


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(3)
