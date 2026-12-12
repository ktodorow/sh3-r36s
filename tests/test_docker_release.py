"""Real Docker CLI → player ZIP boundary; tiny fixture does not certify gameplay."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get("SH3_REAL_BUILD_TESTS") == "1",
                     "requires real Linux ARM64 Docker build")
@unittest.skipUnless((REPO / "SILENT HILL 3/sh3.exe").is_file(),
                     "requires ignored owner executable")
class DockerReleaseTests(unittest.TestCase):
    def test_one_docker_command_exports_player_zip_without_private_inputs(self):
        (REPO / ".port-cache").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="docker-release-", dir=REPO / ".port-cache") as temporary:
            root = Path(temporary)
            for name in ["scripts/build/Dockerfile", ".dockerignore", "scripts/build/native.sh",
                         "scripts/build/check-abi.py", "scripts/build/import-bindings.py",
                         "scripts/host/build.py", "tools/pe2xbe.py", "CREDITS.md",
                         "third_party/xboxrecomp/LICENSE", "scripts/build/check-data.sh",
                         "scripts/required-data.txt", "ports/Silent Hill 3 Play.sh",
                         "ports/Silent Hill 3 Game.sh", "ports/Silent Hill 3.sh",
                         "ports/game-session.sh", "ports/restore-frontend.sh",
                         "ports/performance-governors.py"]:
                if (REPO / name).is_file():
                    target = root / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(REPO / name, target)
            # Replace only game code/generation input with a tiny compilable fixture.
            source = root / "src/runtime/host.c"
            source.parent.mkdir(parents=True)
            source.write_text('#include <stdio.h>\nint main(void) { puts("release fixture"); }\n')
            (root / "tools/regen.sh").write_text('mkdir -p src/recomp/gen\n')
            (root / "CMakeLists.txt").write_text('''cmake_minimum_required(VERSION 3.20)
project(release_fixture C)
if(SH3_GLES_SAMPLES)
  message(FATAL_ERROR "Private diagnostic samples enabled")
endif()
foreach(private .env game/sh3.exe Silent-Hill-3-Definitive-Edition/sh3.exe)
  if(EXISTS "${CMAKE_SOURCE_DIR}/${private}")
    message(FATAL_ERROR "Private input entered source context: ${private}")
  endif()
endforeach()
add_executable(sh3 src/runtime/host.c)
''')
            for name in [".env", "game/sh3.exe", "Silent-Hill-3-Definitive-Edition/sh3.exe"]:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("private canary")
            owner = REPO / "SILENT HILL 3/sh3.exe"
            original_hash = hashlib.sha256(owner.read_bytes()).hexdigest()
            result = subprocess.run([
                "docker", "build", "--platform", "linux/arm64", "--progress", "plain",
                "-f", "scripts/build/Dockerfile", "--target", "release",
                "--build-context", f"game={owner.parent}",
                "--output", "type=local,dest=dist/release", "."],
                cwd=root, capture_output=True, text=True, timeout=300)
            self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-16000:])
            archive = root / "dist/release/sh3-r36s-30fps.zip"
            self.assertTrue(archive.is_file(), "Docker command did not export player ZIP")
            checksum = archive.with_name("SHA256SUMS").read_text().split()[0]
            self.assertEqual(checksum, hashlib.sha256(archive.read_bytes()).hexdigest())
            with zipfile.ZipFile(archive) as package:
                self.assertIn("Silent Hill 3.sh", package.namelist())
                self.assertIn("sh3/gamedata/", package.namelist())
                self.assertFalse(any(n.endswith(("sh3.exe", ".env", ".debug")) or
                                     Path(n).name.lower().startswith("readme")
                                     for n in package.namelist()))
                metadata = json.loads(package.read("sh3/release.json"))
                self.assertIs(metadata["diagnostic_samples"], False)
                binary = package.read("sh3/runtime/sh3")
                self.assertEqual(binary[:5], b"\x7fELF\x02")
                self.assertEqual(struct.unpack_from("<H", binary, 18)[0], 183)
                unpacked = root / "artifact"
                unpacked.mkdir()
                executable = unpacked / "sh3"
                executable.write_bytes(binary)
                executable.chmod(0o755)
            output = subprocess.check_output([
                "docker", "run", "--rm", "--platform", "linux/arm64", "--network", "none",
                "--mount", f"type=bind,src={unpacked},dst=/artifact,readonly",
                "debian@sha256:734a72b3d6142a71993b4bc580ca01d8ca687f77a2c422d96a961d3376b179bc",
                "/artifact/sh3"], text=True)
            self.assertEqual(output.strip(), "release fixture")
            self.assertEqual(hashlib.sha256(owner.read_bytes()).hexdigest(), original_hash)
