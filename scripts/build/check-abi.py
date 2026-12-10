#!/usr/bin/env python3
"""Reject libc requirements newer than the build-only ARM64 compatibility SDK."""
import json
from pathlib import Path
import re
import subprocess
import sys

binary = Path(sys.argv[1])
versions = subprocess.check_output(["readelf", "--version-info", str(binary)], text=True)
names = set(re.findall(r"\bGLIBC_([\w.]+)", versions))
if not names or any(not re.fullmatch(r"\d+(?:\.\d+)+", name) for name in names):
    sys.exit("Missing or unsupported GLIBC version requirements")
required = max(tuple(map(int, name.split('.'))) for name in names)
ceiling = (2, 28)
if required > ceiling:
    sys.exit(f"GLIBC_{'.'.join(map(str, required))} exceeds supported GLIBC_2.28")
print(json.dumps({"maximum_glibc_requirement": '.'.join(map(str, required)),
                  "glibc_build_baseline": "2.28"}, indent=2))
