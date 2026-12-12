#!/usr/bin/env python3
"""Package builder's X11 SDL/Mesa for Scarab VM only. Run inside ARM64 Docker."""
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile


def main():
    base = Path('/usr/lib/aarch64-linux-gnu')
    seeds = [base / name for name in (
        'libSDL2-2.0.so.0', 'libGL.so.1', 'libGLX.so.0', 'libGLdispatch.so.0',
        'libEGL.so.1', 'libEGL_mesa.so.0', 'libGLESv2.so.2', 'libGLX_mesa.so.0',
        'dri/swrast_dri.so')]
    closure = {path.name: path for path in seeds}
    result = subprocess.run(['ldd', *map(str, seeds)], check=True, capture_output=True, text=True)
    for path in re.findall(r'=> (/[^\s]+)', result.stdout):
        source = Path(path)
        if source.name not in {'libc.so.6', 'libm.so.6', 'libdl.so.2', 'libpthread.so.0',
                                'librt.so.1', 'libresolv.so.2'}:
            closure[source.name] = source
    identity = {'vm_only': True, 'target_libc_preserved': True,
                'sha256': {name: hashlib.sha256(path.read_bytes()).hexdigest()
                           for name, path in sorted(closure.items())}}
    identity['packages'] = subprocess.check_output(
        ['dpkg-query', '-W', 'libsdl2-2.0-0', 'libgl1-mesa-dri', 'libegl-mesa0'], text=True)
    with tarfile.open(sys.argv[1], 'w:gz', dereference=True) as archive:
        for name, path in sorted(closure.items()):
            archive.add(path, arcname=name)
        files = {'manifest.json': identity,
                 '50_mesa.json': {'file_format_version': '1.0.0',
                                  'ICD': {'library_path': 'libEGL_mesa.so.0'}}}
        for name, content in files.items():
            payload = (json.dumps(content, indent=2) + '\n').encode()
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
