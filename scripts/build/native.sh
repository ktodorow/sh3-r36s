#!/bin/bash
# Executed only by saved Docker host workflow, never on host or handheld.
set -euo pipefail
[ "$(uname -m)" = aarch64 ] || { echo 'Requires native Linux ARM64 container' >&2; exit 3; }
case "${SH3_OPTIMIZATION:-O2}" in
    O2|O3) ;;
    *) echo 'Unsupported optimization variant' >&2; exit 3 ;;
esac
case "${SH3_LTO:-0}" in
    0) lto_flag='' ;;
    1) lto_flag='-flto=2' ;;
    *) echo 'Unsupported LTO variant' >&2; exit 3 ;;
esac
mkdir -p build/arm64 dist/runtime
# SDL remains firmware-owned; expose builder SDL headers without host libc headers.
for include_dir in /usr/include/SDL2 /usr/include/aarch64-linux-gnu/SDL2; do
    sdk_path="/opt/sh3-sysroot$include_dir"
    if [ -d "$include_dir" ] && [ ! -e "$sdk_path" ]; then
        mkdir -p "$(dirname "$sdk_path")"
        ln -s "$include_dir" "$sdk_path"
    fi
done
dpkg-query -W > build/arm64/packages.txt
cc --version > build/arm64/compiler.txt
getconf GNU_LIBC_VERSION > build/arm64/libc.txt
cp /opt/sh3-sysroot/packages.sha256 build/arm64/sysroot-packages.sha256
"$SH3_PYTHON" -m pip freeze > build/arm64/python.txt
# Reuse only byte-verified output from identical input, generator and image.
if [ -f build/generation-key.txt ] && [ "$(cat build/generation-key.txt)" = "$SH3_GENERATION_KEY" ] && \
    [ -s build/generated.sha256 ] && sha256sum -c build/generated.sha256 >/dev/null 2>&1; then
    echo 'Reusing verified generated code.'
else
    sh tools/regen.sh > build/arm64/generation.stdout.txt 2> build/arm64/generation.stderr.txt
    find src/recomp/gen -type f -print0 | sort -z | xargs -0 sha256sum > build/generated.sha256
    printf '%s\n' "$SH3_GENERATION_KEY" > build/generation-key.txt
fi
"$SH3_PYTHON" scripts/build/import-bindings.py "$SH3_EXE" build/arm64/generated/compiled_imports.h
samples=OFF
case "${SH3_DIAGNOSTIC_SAMPLES:-1}" in
    0) ;;
    1)
        "$SH3_PYTHON" scripts/build/shader-samples.py "$SH3_EXE" build/arm64/generated/shader_samples.h
        samples=ON ;;
    *) echo 'Unsupported diagnostic sample mode' >&2; exit 3 ;;
esac
# Explicit flags also update warm caches; late toolchain/ARG1 changes can be ignored.
cmake -S . -B build/arm64 -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo \
    -DCMAKE_SYSROOT=/opt/sh3-sysroot \
    -DSH3_GLES_SAMPLES="$samples" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
    -DCMAKE_C_FLAGS_RELWITHDEBINFO="-${SH3_OPTIMIZATION:-O2} -g -DNDEBUG" \
    -DCMAKE_C_FLAGS="-mcpu=cortex-a35 -B/opt/sh3-sysroot/usr/lib/aarch64-linux-gnu/ -ffile-prefix-map=/work=.${lto_flag:+ $lto_flag}" \
    -DCMAKE_EXE_LINKER_FLAGS="-fwrapv -fno-strict-aliasing -Wl,--allow-shlib-undefined${lto_flag:+ $lto_flag}"
cmake --build build/arm64 --parallel "${SH3_BUILD_JOBS:-2}"
objcopy --only-keep-debug build/arm64/sh3 dist/runtime/sh3.debug
strip --strip-unneeded -o dist/runtime/sh3 build/arm64/sh3
objcopy --add-gnu-debuglink=dist/runtime/sh3.debug dist/runtime/sh3
file dist/runtime/sh3 > dist/runtime/elf.txt
readelf -h -l -d -V dist/runtime/sh3 > dist/runtime/readelf.txt
"$SH3_PYTHON" scripts/build/check-abi.py dist/runtime/sh3 > dist/runtime/abi.json
(cd dist/runtime && sha256sum sh3 > artifacts.sha256)
