# syntax=docker/dockerfile:1
FROM debian@sha256:734a72b3d6142a71993b4bc580ca01d8ca687f77a2c422d96a961d3376b179bc AS toolchain
LABEL org.sh3-r36s.build="native-arm64"
RUN rm -f /etc/apt/sources.list.d/debian.sources && \
    printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261111T000000Z/ bookworm main\n' > /etc/apt/sources.list && \
    printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20261111T000000Z/ bookworm-security main\n' >> /etc/apt/sources.list && \
    apt-get -o Acquire::Check-Valid-Until=false update && \
    apt-get install -y --no-install-recommends build-essential cmake ninja-build \
        python3 python3-venv libsdl2-dev pkg-config file ca-certificates && \
    rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/sh3-python && \
    /opt/sh3-python/bin/pip install --no-cache-dir --only-binary=:all: capstone==5.0.6
ENV SH3_PYTHON=/opt/sh3-python/bin/python3
# Compile with current GCC, link against Debian 10's older ARM64 libc ABI.
# Extract data only: never install these packages into the builder's host libc.
RUN python3 - <<'PY'
import hashlib, os, pathlib, subprocess, tempfile, urllib.request
packages = [
    ('pool/main/g/glibc/libc6_2.28-10+deb10u1_arm64.deb',
     '09f5e92b1527cdc06b757499bb4d97ddf1b064fc3d163f978e5de18b131cd330'),
    ('pool/main/g/glibc/libc6-dev_2.28-10+deb10u1_arm64.deb',
     '04097716018288cef8b82339faa1a9847838b89f39574b5b169f4657da8bf269'),
    ('pool/main/l/linux/linux-libc-dev_4.19.249-2_arm64.deb',
     'e9a92d71d62655f673433c345a03fecaa4292f93c6572b28fd3d16dcfd1cc7f6'),
]
root = pathlib.Path('/opt/sh3-sysroot')
root.mkdir()
with tempfile.TemporaryDirectory() as temporary:
    for name, expected in packages:
        data = urllib.request.urlopen('https://archive.debian.org/debian/' + name).read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit('Sysroot package checksum mismatch: ' + name)
        archive = pathlib.Path(temporary) / pathlib.Path(name).name
        archive.write_bytes(data)
        subprocess.run(['dpkg-deb', '--extract', str(archive), str(root)], check=True)
# Debian development symlinks must stay inside this relocatable SDK.
for path in root.rglob('*'):
    if path.is_symlink() and (target := os.readlink(path)).startswith('/'):
        path.unlink()
        path.symlink_to(os.path.relpath(root / target.lstrip('/'), path.parent))
(root / 'packages.sha256').write_text(''.join(f'{sha}  {name}\n' for name, sha in packages))
PY
WORKDIR /work

# Prepare empty writable mountpoints inside the allowlisted source snapshot.
FROM toolchain AS source
COPY . .
RUN mkdir -p build dist src/recomp/gen

# Owner executable is mounted read-only and never copied into build layers.
FROM toolchain AS port-build
ENV SH3_EXE=/owner/sh3.exe \
    SH3_DIAGNOSTIC_SAMPLES=0 SH3_OPTIMIZATION=O2 SH3_LTO=0
ARG SOURCE_COMMIT=local-build
ARG SOURCE_DATE_EPOCH=946684800
RUN --mount=type=bind,from=source,source=/work,target=/work \
    --mount=type=bind,from=game,source=sh3.exe,target=/owner/sh3.exe \
    --mount=type=tmpfs,target=/work/build \
    --mount=type=tmpfs,target=/work/src/recomp/gen \
    --mount=type=tmpfs,target=/work/dist <<'SH'
set -eu
export SH3_GENERATION_KEY=clean-release
bash scripts/build/native.sh
python3 - <<'PY'
import hashlib, os, runpy, shutil
from pathlib import Path
build = runpy.run_path('scripts/host/build.py')
build['package_release'](Path('dist/runtime'),
                         hashlib.sha1(Path(os.environ['SH3_EXE']).read_bytes()).hexdigest(),
                         os.environ['SOURCE_DATE_EPOCH'], os.environ['SOURCE_COMMIT'])
shutil.copytree('dist/release', '/export')
PY
SH

FROM scratch AS release
COPY --from=port-build /export/ /

# Preserve the existing reusable image workflow as default target.
FROM toolchain AS development
