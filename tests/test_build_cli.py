"""Saved host CLI boundary; Docker is external, fixtures never prove target runtime."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[1]


class ReleasePackageTests(unittest.TestCase):
    def test_player_archive_omits_readmes_and_keeps_empty_game_data_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ["scripts/host/build.py", "README.md", "CREDITS.md",
                         "third_party/xboxrecomp/LICENSE", "scripts/build/check-data.sh",
                         "scripts/required-data.txt", "ports/Silent Hill 3 Play.sh",
                         "ports/Silent Hill 3 Game.sh", "ports/Silent Hill 3.sh",
                         "ports/game-session.sh", "ports/restore-frontend.sh",
                         "ports/performance-governors.py"]:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(REPO / name, target)
            runtime = root / "runtime"
            runtime.mkdir()
            (runtime / "sh3").write_bytes(b"public native artifact fixture")
            result = subprocess.run(
                ["python3", "-c",
                 "import runpy; from pathlib import Path; "
                 "runpy.run_path('scripts/host/build.py')['package_release']("
                 "Path('runtime'), 'fixture-input', '1700000000', 'fixture-commit')"],
                cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with zipfile.ZipFile(root / "dist/release/sh3-r36s-30fps.zip") as archive:
                self.assertFalse(any(Path(name).name.lower().startswith('readme')
                                     for name in archive.namelist()))
                archive.extractall(root / "installed")
            self.assertEqual(list((root / "installed/sh3/gamedata").iterdir()), [])
            self.assertEqual((root / "installed/sh3/runtime/sh3").read_bytes(),
                             b"public native artifact fixture")


@unittest.skipUnless((REPO / "SILENT HILL 3/sh3.exe").is_file(), "requires ignored owner installation")
class BuildCliTests(unittest.TestCase):
    def setUp(self):
        (REPO / ".port-cache").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="build-cli-", dir=REPO / ".port-cache")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ["scripts/host/build.py", "scripts/host/r36s.py", "scripts/device/check-data.sh",
                     "scripts/build/check-data.sh", "scripts/build/import-bindings.py", "tools/pe2xbe.py",
                     "scripts/required-data.txt", "scripts/build/Dockerfile",
                     "scripts/build/check-abi.py",
                     ".gitignore", "CMakeLists.txt"]:
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / name, dest)
        (self.root / ".env").write_text("SH3_GAME_DIR=" + shlex.quote(str(REPO / "SILENT HILL 3")) + "\n")
        commands = self.root / "bin"
        commands.mkdir()
        docker = commands / "docker"
        docker.write_text('#!/bin/sh\nprintf "Docker daemon unavailable\\n" >&2\nexit 42\n')
        docker.chmod(0o755)
        self.env = {**os.environ, "PATH": f"{commands}:{os.environ['PATH']}",
                    "GIT_DIR": str(REPO / ".git"), "GIT_WORK_TREE": str(self.root), "GIT_OPTIONAL_LOCKS": "0"}

    def test_unavailable_docker_retains_failed_build_status_and_selected_input_identity(self):
        final = self.root / "dist/runtime/sh3"
        final.parent.mkdir(parents=True)
        final.write_bytes(b"previous final artifact")
        result = subprocess.run(["python3", str(self.root / "scripts/host/build.py")],
                                cwd=self.root, env=self.env, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 42, result.stderr)
        runs = list((self.root / ".port-cache/builds").iterdir())
        self.assertEqual(len(runs), 1)
        run = runs[0]
        self.assertEqual((run / "exit-status.txt").read_text().strip(), "42")
        self.assertIn("Docker daemon unavailable", (run / "image.stderr.txt").read_text())
        self.assertTrue((run / "build-inputs.json").is_file(), "failed build lost selected input identity")
        self.assertEqual(json.loads((run / "build-inputs.json").read_text())["input_sha1"],
                         "d851669ef609b3164e3581aa8dcfbfaec866cb79")
        self.assertEqual(final.read_bytes(), b"previous final artifact")

    def test_selected_optimization_survives_unavailable_docker_in_build_identity(self):
        result = subprocess.run(["python3", str(self.root / "scripts/host/build.py"),
                                 "--optimization", "O3"],
                                cwd=self.root, env=self.env, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 42, result.stderr)
        runs = list((self.root / ".port-cache/builds").iterdir())
        self.assertEqual(len(runs), 1)
        identity = json.loads((runs[0] / "build-inputs.json").read_text())
        self.assertEqual(identity.get("optimization"), "O3",
                         "requested compiler variant lost from reproducible build identity")

    def test_build_needs_no_device_connection_tooling(self):
        (self.root / "scripts/host/r36s.py").unlink()
        shutil.rmtree(self.root / "scripts/device")
        result = subprocess.run(["python3", str(self.root / "scripts/host/build.py")],
                                cwd=self.root, env=self.env, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 42, result.stderr + result.stdout)
        run, = (self.root / ".port-cache/builds").iterdir()
        self.assertEqual(json.loads((run / "build-inputs.json").read_text())["input_sha1"],
                         "d851669ef609b3164e3581aa8dcfbfaec866cb79")

    def test_release_build_excludes_private_shader_samples_from_recorded_configuration(self):
        result = subprocess.run(["python3", str(self.root / "scripts/host/build.py"), "--release"],
                                cwd=self.root, env=self.env, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 42, result.stderr + result.stdout)
        run, = (self.root / ".port-cache/builds").iterdir()
        identity = json.loads((run / "build-inputs.json").read_text())
        self.assertIs(identity["diagnostic_shader_samples"], False)

    @unittest.skipUnless(os.environ.get("SH3_REAL_BUILD_TESTS") == "1",
                         "requires real Linux ARM64 Docker build")
    def test_native_runs_with_legacy_and_builder_libc_after_cached_host_build(self):
        source = self.root / "src/runtime/host.c"
        source.parent.mkdir(parents=True)
        source.write_text('''#define _GNU_SOURCE
#include <dlfcn.h>
#include <pthread.h>
#include <SDL2/SDL.h>
#include <SDL2/SDL_opengl.h>
#include <stdio.h>
#include <sys/stat.h>
#include <time.h>
static void *worker(void *p) { return p; }
int main(void) {
    SDL_version version; SDL_VERSION(&version);
    if (version.major != 2) return 2;
    pthread_t thread; void *result; struct stat st; Dl_info info; timer_t timer;
    if (pthread_create(&thread, NULL, worker, (void *)42) ||
        pthread_join(thread, &result) || stat("/artifact/sh3", &st) ||
        !dladdr((void *)puts, &info) ||
        timer_create(CLOCK_MONOTONIC, NULL, &timer) || timer_delete(timer)) return 1;
    printf("legacy runtime %ld\\n", (long)result);
    return 0;
}
''')
        (self.root / "CMakeLists.txt").write_text(
            'cmake_minimum_required(VERSION 3.20)\nproject(abi_check C)\n'
            'add_executable(sh3 src/runtime/host.c)\n'
            'find_package(SDL2 REQUIRED)\n'
            'target_link_libraries(sh3 PRIVATE SDL2::SDL2 pthread dl rt)\n')
        shutil.copyfile(REPO / "scripts/build/native.sh", self.root / "scripts/build/native.sh")
        generator = self.root / "tools/regen.sh"
        generator.parent.mkdir(exist_ok=True)
        generator.write_text('mkdir -p src/recomp/gen\nprintf "fixture\\n" > src/recomp/gen/input.txt\n')
        (self.root / "scripts/build/shader-samples.py").write_text(
            'from pathlib import Path\nimport sys\np = Path(sys.argv[2])\n'
            'p.parent.mkdir(parents=True, exist_ok=True)\np.write_text("/* fixture */\\n")\n')
        native = self.root / "scripts/build/native.sh"
        production = native.read_text()
        # Populate a real prior host-toolchain cache through the same public CLI.
        native.write_text('''#!/bin/bash
set -euo pipefail
mkdir -p build/arm64 dist/runtime
cmake -S . -B build/arm64 -G Ninja
cmake --build build/arm64
cp build/arm64/sh3 dist/runtime/sh3
dpkg-query -W > build/arm64/packages.txt
cc --version > build/arm64/compiler.txt
getconf GNU_LIBC_VERSION > build/arm64/libc.txt
python3 --version > build/arm64/python.txt
''')
        warm = subprocess.run(["python3", str(self.root / "scripts/host/build.py")],
                              cwd=self.root, env={**self.env, "PATH": os.environ["PATH"]},
                              capture_output=True, text=True, timeout=90)
        self.assertEqual(warm.returncode, 0, warm.stdout + warm.stderr)
        native.write_text(production)
        built = subprocess.run(["python3", str(self.root / "scripts/host/build.py")],
                               cwd=self.root, env={**self.env, "PATH": os.environ["PATH"]},
                               capture_output=True, text=True, timeout=300)
        failures = '\n'.join(p.read_text()[-6000:] for p in
                             sorted((self.root / '.port-cache/builds').glob('*/*.txt'))
                             if p.name.endswith(('stdout.txt', 'stderr.txt')))
        self.assertEqual(built.returncode, 0, built.stderr + built.stdout + failures)
        image = "sh3-r36s-build:" + hashlib.sha256(
            (self.root / "scripts/build/Dockerfile").read_bytes()).hexdigest()[:16]
        docker = ["docker", "run", "--rm", "--platform", "linux/arm64", "--network", "none",
                  "--mount", f"type=bind,src={self.root / 'dist/runtime'},dst=/artifact,readonly", image]
        versions = subprocess.check_output([*docker, "readelf", "--version-info", "/artifact/sh3"],
                                           text=True)
        import re
        required = {tuple(map(int, v.split('.'))) for v in re.findall(r'GLIBC_(\d+\.\d+)', versions)}
        self.assertTrue(required)
        self.assertLessEqual(max(required), (2, 28), versions)
        for loader in ([], ["/opt/sh3-sysroot/lib/ld-linux-aarch64.so.1", "--library-path",
                            "/opt/sh3-sysroot/lib/aarch64-linux-gnu"]):
            output = subprocess.check_output([*docker, *loader, "/artifact/sh3"], text=True)
            self.assertEqual(output.strip(), "legacy runtime 42")

    @unittest.skipUnless(os.environ.get("SH3_REAL_BUILD_TESTS") == "1",
                         "requires real Linux ARM64 Docker build")
    def test_build_rejects_new_libc_before_replacing_previous_artifact(self):
        source = self.root / "src/runtime/host.c"
        source.parent.mkdir(parents=True)
        source.write_text('#include <stdio.h>\nint main(void) { puts("too new"); }\n')
        # An accidental absolute host library bypasses the selected sysroot.
        (self.root / "CMakeLists.txt").write_text(
            'cmake_minimum_required(VERSION 3.20)\nproject(abi_escape C)\n'
            'add_executable(sh3 src/runtime/host.c)\n'
            'target_link_libraries(sh3 PRIVATE /usr/lib/aarch64-linux-gnu/libc.so.6)\n')
        shutil.copyfile(REPO / "scripts/build/native.sh", self.root / "scripts/build/native.sh")
        generator = self.root / "tools/regen.sh"
        generator.parent.mkdir(exist_ok=True)
        generator.write_text('mkdir -p src/recomp/gen\nprintf "fixture\\n" > src/recomp/gen/input.txt\n')
        previous = self.root / "dist/runtime/sh3"
        previous.parent.mkdir(parents=True)
        previous.write_bytes(b"previous reviewed artifact")
        for name in ["CREDITS.md", "third_party/xboxrecomp/LICENSE",
                     "ports/Silent Hill 3 Play.sh", "ports/Silent Hill 3 Game.sh",
                     "ports/Silent Hill 3.sh", "ports/game-session.sh",
                     "ports/restore-frontend.sh", "ports/performance-governors.py"]:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / name, target)
        built = subprocess.run(["python3", str(self.root / "scripts/host/build.py"), "--release"],
                               cwd=self.root, env={**self.env, "PATH": os.environ["PATH"]},
                               capture_output=True, text=True, timeout=90)
        self.assertNotEqual(built.returncode, 0, "newer libc artifact was accepted")
        run, = (self.root / ".port-cache/builds").iterdir()
        self.assertIn("GLIBC_2.34 exceeds supported GLIBC_2.28",
                      (run / "build.stderr.txt").read_text())
        self.assertEqual(previous.read_bytes(), b"previous reviewed artifact")
        self.assertFalse((self.root / "dist/release/sh3-r36s-30fps.zip").exists())

    @unittest.skipUnless(os.environ.get("SH3_REAL_BUILD_TESTS") == "1",
                         "requires real Linux ARM64 Docker build")
    def test_release_produces_installable_zip_without_private_inputs(self):
        source = self.root / "src/runtime/host.c"
        source.parent.mkdir(parents=True)
        source.write_text('#include <stdio.h>\nint main(void) { puts("release native fixture"); }\n')
        (self.root / "CMakeLists.txt").write_text(
            'cmake_minimum_required(VERSION 3.20)\nproject(release_check C)\n'
            'if(SH3_GLES_SAMPLES)\nmessage(FATAL_ERROR "Private samples enabled")\nendif()\n'
            'add_executable(sh3 src/runtime/host.c)\n')
        shutil.copyfile(REPO / "scripts/build/native.sh", self.root / "scripts/build/native.sh")
        generator = self.root / "tools/regen.sh"
        generator.parent.mkdir(exist_ok=True)
        generator.write_text('mkdir -p src/recomp/gen\nprintf "fixture\\n" > src/recomp/gen/input.txt\n')
        for name in ["README.md", "CREDITS.md", "third_party/xboxrecomp/LICENSE",
                     "ports/Silent Hill 3 Play.sh", "ports/Silent Hill 3 Game.sh",
                     "ports/Silent Hill 3.sh", "ports/game-session.sh",
                     "ports/restore-frontend.sh", "ports/performance-governors.py"]:
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / name, dest)
        result = subprocess.run(["python3", str(self.root / "scripts/host/build.py"), "--release"],
                                cwd=self.root, env={**self.env, "PATH": os.environ["PATH"]},
                                capture_output=True, text=True, timeout=180)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        archive = self.root / "dist/release/sh3-r36s-30fps.zip"
        self.assertTrue(archive.is_file(), "release command must produce ready-to-copy archive")
        with zipfile.ZipFile(archive) as package:
            names = package.namelist()
            self.assertEqual([n for n in names if '/' not in n and n.endswith('.sh')],
                             ["Silent Hill 3.sh"])
            self.assertIn("sh3/runtime/sh3", names)
            self.assertIn("sh3/preflight/scripts/build/check-data.sh", names)
            self.assertEqual(package.read("sh3/runtime/input.sha1").decode().strip(),
                             "d851669ef609b3164e3581aa8dcfbfaec866cb79")
            self.assertFalse(any(n.endswith(('sh3.exe', '.debug', 'data.sys', '.env')) or
                                 '/reports/' in n or '/scripts/device/' in n for n in names))
            binary = self.root / "unpacked/sh3"
            binary.parent.mkdir()
            binary.write_bytes(package.read("sh3/runtime/sh3"))
            binary.chmod(0o755)
        image = "sh3-r36s-build:" + hashlib.sha256(
            (self.root / "scripts/build/Dockerfile").read_bytes()).hexdigest()[:16]
        output = subprocess.check_output([
            "docker", "run", "--rm", "--platform", "linux/arm64", "--network", "none",
            "--mount", f"type=bind,src={binary.parent},dst=/artifact,readonly",
            image, "/artifact/sh3"], text=True).strip()
        self.assertEqual(output, "release native fixture")

    @unittest.skipUnless(os.environ.get("SH3_REAL_BUILD_TESTS") == "1",
                         "requires real Linux ARM64 Docker build")
    def test_lto_variant_builds_real_artifact_and_can_restore_non_lto(self):
        source = self.root / "src/runtime/host.c"
        source.parent.mkdir(parents=True)
        source.write_text('#include <limits.h>\n#include <stdio.h>\n'
                          'extern int fold(int);\nint main(void) { volatile int n = INT_MAX; '
                          'printf("%d %d\\n", fold(n), fold(6)); }\n')
        (source.parent / "helper.c").write_text('int fold(int n) { return (n + 1) * 6; }\n')
        (self.root / "CMakeLists.txt").write_text(
            'cmake_minimum_required(VERSION 3.20)\nproject(lto_check C)\n'
            'add_executable(sh3 src/runtime/host.c src/runtime/helper.c)\n'
            'target_compile_options(sh3 PRIVATE -fwrapv -fno-strict-aliasing)\n')
        # Keep production native build script; replace only external data generation.
        shutil.copyfile(REPO / "scripts/build/native.sh", self.root / "scripts/build/native.sh")
        generator = self.root / "tools/regen.sh"
        generator.parent.mkdir(exist_ok=True)
        generator.write_text('mkdir -p src/recomp/gen\nprintf "fixture\\n" > src/recomp/gen/input.txt\n')
        (self.root / "scripts/build/shader-samples.py").write_text(
            'from pathlib import Path\nimport sys\np = Path(sys.argv[2])\n'
            'p.parent.mkdir(parents=True, exist_ok=True)\np.write_text("/* fixture */\\n")\n')
        env = {**self.env, "PATH": os.environ["PATH"]}
        image = "sh3-r36s-build:" + hashlib.sha256(
            (self.root / "scripts/build/Dockerfile").read_bytes()).hexdigest()[:16]
        for selected in (True, False):
            result = subprocess.run(["python3", str(self.root / "scripts/host/build.py"),
                                     "--optimization", "O3", *(["--lto"] if selected else [])],
                                    cwd=self.root, env=env, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            runs = sorted((self.root / ".port-cache/builds").iterdir())
            identity = json.loads((runs[-1] / "build-inputs.json").read_text())
            self.assertEqual(identity.get("lto"), selected)
            commands = json.loads((self.root / "build/arm64/compile_commands.json").read_text())
            for command in commands:
                flags = command['command']
                self.assertEqual('-flto=2' in flags, selected)
                self.assertIn('-mcpu=cortex-a35', flags)
                self.assertIn('-O3', flags)
                self.assertIn('-fwrapv', flags)
                self.assertIn('-fno-strict-aliasing', flags)
                self.assertNotIn('-ffast-math', flags)
            output = subprocess.check_output([
                "docker", "run", "--rm", "--platform", "linux/arm64", "--network", "none",
                "--mount", f"type=bind,src={self.root / 'dist/runtime'},dst=/artifact,readonly",
                image, "/artifact/sh3"], text=True).strip()
            self.assertEqual(output, '0 42', 'compiler variant changed signed-wrap example')
            object_sections = subprocess.check_output([
                "docker", "run", "--rm", "--platform", "linux/arm64", "--network", "none",
                "--mount", f"type=bind,src={self.root / 'build/arm64'},dst=/compile,readonly",
                image, "readelf", "-SW", "/compile/CMakeFiles/sh3.dir/src/runtime/helper.c.o"], text=True)
            self.assertEqual('.gnu.lto_' in object_sections, selected,
                             'actual object does not match requested LTO mode')

    @unittest.skipUnless(os.environ.get("SH3_REAL_BUILD_TESTS") == "1",
                         "requires real Linux ARM64 Docker build")
    def test_changed_source_rebuilds_when_its_mtime_predates_cached_object(self):
        source = self.root / "src/runtime/host.c"
        source.parent.mkdir(parents=True)
        source.write_text('#include <stdio.h>\nint main(void) { puts("first"); }\n')
        (self.root / "CMakeLists.txt").write_text(
            'cmake_minimum_required(VERSION 3.20)\nproject(cache_check C)\n'
            'add_executable(sh3 src/runtime/host.c)\n')
        (self.root / "scripts/build/native.sh").write_text('''#!/bin/bash
set -euo pipefail
mkdir -p build/arm64 dist/runtime
cmake -S . -B build/arm64 -G Ninja
cmake --build build/arm64
cp build/arm64/sh3 dist/runtime/sh3
dpkg-query -W > build/arm64/packages.txt
cc --version > build/arm64/compiler.txt
getconf GNU_LIBC_VERSION > build/arm64/libc.txt
python3 --version > build/arm64/python.txt
''')
        env = {**self.env, "PATH": os.environ["PATH"]}
        image = "sh3-r36s-build:" + hashlib.sha256(
            (self.root / "scripts/build/Dockerfile").read_bytes()).hexdigest()[:16]

        def build_and_run():
            result = subprocess.run(["python3", str(self.root / "scripts/host/build.py")],
                                    cwd=self.root, env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            return subprocess.check_output([
                "docker", "run", "--rm", "--platform", "linux/arm64", "--mount",
                f"type=bind,src={self.root / 'dist/runtime'},dst=/artifact,readonly",
                image, "/artifact/sh3"], text=True).strip()

        self.assertEqual(build_and_run(), "first")
        source.write_text('#include <stdio.h>\nint main(void) { puts("second"); }\n')
        os.utime(source, ns=(1_000_000_000, 1_000_000_000))
        self.assertEqual(build_and_run(), "second",
                         "build identity changed but executable still contains old source")

        # A failed build may already have replaced objects; returning to a known
        # source revision must not reuse those partially changed objects.
        native = self.root / "scripts/build/native.sh"
        good_native, good_source = native.read_text(), source.read_text()
        source.write_text('#include <stdio.h>\nint main(void) { puts("failed revision"); }\n')
        native.write_text(good_native + 'exit 17\n')
        failed = subprocess.run(["python3", str(self.root / "scripts/host/build.py")],
                                cwd=self.root, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(failed.returncode, 17, failed.stderr + failed.stdout)
        native.write_text(good_native)
        source.write_text(good_source)
        os.utime(source, ns=(1_000_000_000, 1_000_000_000))
        self.assertEqual(build_and_run(), "second", "failed build poisoned reverted source")


class BuildCleanupCliTests(unittest.TestCase):
    def test_optional_docker_cleanup_removes_owned_unused_resources_and_preserves_other_projects(self):
        with tempfile.TemporaryDirectory(prefix="cleanup-docker-", dir=REPO / ".port-cache") as temp:
            root = Path(temp)
            cli = root / "scripts/host/clean-build.py"
            cli.parent.mkdir(parents=True)
            shutil.copyfile(REPO / "scripts/host/clean-build.py", cli)
            resources = root / "resources"
            resources.mkdir()
            for name in ["owned-container", "owned-image", "other-container", "other-image"]:
                (resources / name).touch()
            commands = root / "bin"
            commands.mkdir()
            docker = commands / "docker"
            docker.write_text('''#!/bin/sh
case "$1 $2" in
  'ps -q') exit 0 ;;
  'ps -aq') echo abcd1234 ;;
  'image ls') echo '{"Repository":"sh3-r36s-build","Tag":"fixture","ID":"sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}' ;;
  'container rm') [ "$3" = abcd1234 ] && rm "$RESOURCES/owned-container" ;;
  'image rm') [ "$3" = sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa ] && rm "$RESOURCES/owned-image" ;;
  *) exit 3 ;;
esac
''')
            docker.chmod(0o755)
            result = subprocess.run(["python3", str(cli), "--docker"], cwd=root,
                                    env={**os.environ, "PATH": f"{commands}:{os.environ['PATH']}", "RESOURCES": str(resources)},
                                    capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((resources / "owned-container").exists())
            self.assertFalse((resources / "owned-image").exists())
            self.assertTrue((resources / "other-container").exists())
            self.assertTrue((resources / "other-image").exists())

    def test_cleanup_removes_only_disposable_build_tree(self):
        (REPO / ".port-cache").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="cleanup-cli-", dir=REPO / ".port-cache") as temp:
            root = Path(temp)
            cli = root / "scripts/host/clean-build.py"
            cli.parent.mkdir(parents=True)
            if (REPO / "scripts/host/clean-build.py").is_file():
                shutil.copyfile(REPO / "scripts/host/clean-build.py", cli)
            preserved = ["src/keep.c", "src/recomp/gen/keep.c", "dist/runtime/sh3", ".env",
                         ".port-cache/builds/prior/stdout.txt", "r36s-dumps/sh3/prior/stdout.txt"]
            for name in [*preserved, "build/arm64/disposable.o"]:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"preserve me")
            commands = root / "bin"
            commands.mkdir()
            docker = commands / "docker"
            docker.write_text("#!/bin/sh\nexit 0\n")
            docker.chmod(0o755)
            result = subprocess.run(["python3", str(cli)], cwd=root,
                                    env={**os.environ, "PATH": f"{commands}:{os.environ['PATH']}"},
                                    capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((root / "build").exists())
            for name in preserved:
                self.assertEqual((root / name).read_bytes(), b"preserve me", name)


if __name__ == "__main__":
    unittest.main()
