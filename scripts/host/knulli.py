#!/usr/bin/env python3
"""Unattended, key-only KnulliUTM probes; never dispatch to another saved target."""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import shlex
import subprocess
import tarfile
import uuid

from r36s import ROOT, check_ignores, config, extract_evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['inventory', 'install', 'launch', 'observe', 'stop', 'input', 'scarab'])
    parser.add_argument('--key', choices=['Return', 'Escape', 'Down', 'Up', 'Left', 'Right', 'w', 's', 'a', 'd'])
    parser.add_argument('--hold-ms', type=int, choices=[250, 1000, 2000], default=250)
    parser.add_argument('--package', type=Path)
    parser.add_argument('--reviewed-helpers', type=Path)
    parser.add_argument('--upload-game-data', action='store_true')
    parser.add_argument('--original-scarab', action='store_true')
    parser.add_argument('--vm-graphics', type=Path, help='Docker-built VM-only SDL/Mesa archive')
    args = parser.parse_args()
    if args.action == 'input' and not args.key:
        parser.error('input requires --key')
    if args.action in {'install', 'launch'} and not args.reviewed_helpers:
        parser.error(args.action + ' requires --reviewed-helpers from fresh inventory')
    if args.action == 'install' and not args.package:
        parser.error('install requires --package')
    if args.original_scarab and not args.vm_graphics:
        parser.error('--original-scarab requires --vm-graphics')
    if args.original_scarab and args.action != 'launch':
        parser.error('--original-scarab applies to launch only')
    check_ignores()
    cfg = config()
    if cfg.get('R36S_TARGET') != 'knulliutm' or cfg.get('R36S_PORT') != 'sh3':
        raise ValueError('Select KnulliUTM active profile explicitly before connecting')
    host, tcp = cfg.get('R36S_HOST', ''), cfg.get('R36S_SSH_PORT', '')
    if not re.fullmatch(r'[A-Za-z0-9_.@-]+', host) or host.startswith('-'):
        raise ValueError('Invalid configured SSH destination')
    if not tcp.isdigit() or not 1 <= int(tcp) <= 65535:
        raise ValueError('Configure confirmed TCP port')
    key = Path(cfg.get('R36S_SSH_KEY', '')).expanduser()
    if not key.is_file() or cfg.get('R36S_SSH_PASSWORD'):
        raise ValueError('KnulliUTM requires explicit private key and blank password')
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ-') + uuid.uuid4().hex[:6]
    out = ROOT / 'r36s-dumps/sh3' / run_id
    out.mkdir(parents=True)
    remote = '/userdata/roms/ports/sh3/runs/' + run_id
    status = {'run_id': run_id, 'target': 'knulliutm', 'action': args.action,
              'execution': 'not-attempted', 'collection': 'not-attempted'}
    cache = ROOT / '.port-cache/ssh'
    cache.mkdir(parents=True, exist_ok=True)
    options = ['-i', str(key), '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes',
               '-o', 'StrictHostKeyChecking=accept-new', '-o', 'ConnectTimeout=10',
               '-o', 'LogLevel=ERROR', '-o', 'UserKnownHostsFile=' + str(cache / 'knulli_known_hosts')]
    private = sorted({str(key), host, host.rsplit('@', 1)[-1],
                      *[v for k, v in cfg.items() if v and ('PASSWORD' in k or k.startswith('REFERENCE_'))]},
                     key=len, reverse=True)

    def command(name, argv, data=None, timeout=120):
        try:
            result = subprocess.run(argv, input=data, capture_output=True, timeout=timeout,
                                    cwd=ROOT, start_new_session=True)
            code, stdout, stderr = result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired as error:
            code, stdout, stderr = 124, error.stdout or b'', error.stderr or b''
        for suffix, value in [('stdout', stdout), ('stderr', stderr)]:
            text = value.decode(errors='replace')
            for secret in private:
                text = text.replace(secret, '[private]')
            (out / f'{name}.{suffix}.txt').write_text(text)
        return code

    files = ['scripts/device/knulli.sh', 'scripts/device/inventory.sh', 'scripts/device/release.py',
             'scripts/device/knulli-scarab-session.sh']
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode='w:gz') as archive:
        for name in files:
            archive.add(ROOT / name, arcname=Path(name).name)
        if args.package:
            archive.add(args.package, arcname='release.zip')
            status['package_sha256'] = hashlib.sha256(args.package.read_bytes()).hexdigest()
        if args.reviewed_helpers:
            archive.add(args.reviewed_helpers / 'device/portmaster-files.sha256', arcname='review.sha256')
        if args.vm_graphics:
            archive.add(args.vm_graphics, arcname='vm-graphics.tar.gz')
            status['vm_graphics_sha256'] = hashlib.sha256(args.vm_graphics.read_bytes()).hexdigest()
    (out / 'source-identity.json').write_text(json.dumps({
        name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        for name in [*files, 'scripts/host/knulli.py']}, indent=2) + '\n')
    try:
        script = (f'umask 077; mkdir -p {shlex.quote(remote)} && '
                  f'tar -xzf - -C {shlex.quote(remote)}')
        status['execution'] = command('deploy', ['ssh', *options, '-p', tcp, host, script], payload.getvalue())
        if status['execution'] == 0 and args.upload_game_data:
            source = Path(cfg.get('SH3_GAME_DIR') or ROOT / 'SILENT HILL 3')
            status['execution'] = command('upload', ['scp', '-O', '-r', *options, '-P', tcp,
                str(source / 'sh3.exe'), str(source / 'data'), host + ':' + remote + '/'], timeout=1800)
        if status['execution'] == 0:
            script = f'bash {shlex.quote(remote + "/knulli.sh")} {args.action} {shlex.quote(remote)}'
            if args.action == 'input':
                script += ' ' + shlex.quote(args.key) + ' ' + str(args.hold_ms)
            if args.original_scarab:
                script += ' scarab'
            status['execution'] = command('execute', ['ssh', *options, '-p', tcp, host, script])
    finally:
        archive = out / 'device.evidence.tar.gz'
        status['collection'] = command('collect', ['scp', '-O', *options, '-P', tcp,
            host + ':' + remote + '.evidence.tar.gz', str(archive)])
        if status['collection'] == 0:
            try:
                extract_evidence(archive, out / 'device')
            except (ValueError, OSError, tarfile.TarError):
                status['collection'] = 3
        (out / 'status.json').write_text(json.dumps(status, indent=2) + '\n')
    print(out)
    return 0 if status['execution'] == status['collection'] == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
