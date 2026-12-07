#!/usr/bin/env python3
"""Record import slots used by statically compiled game code; run inside Docker."""
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from pe2xbe import parse_imports, parse_pe


def main():
    source, output = map(Path, sys.argv[1:])
    data = source.read_bytes()
    pe = parse_pe(data)
    rows = []
    for entry in parse_imports(data, pe):
        slot = int(entry['iat'], 16)
        rva = slot - pe['base']
        section = next(s for s in pe['secs'] if s['va'] <= rva < s['va'] + s['rs'])
        lookup, = struct.unpack_from('<I', data, section['ro'] + rva - section['va'])
        name = entry['name']
        if name.startswith('#'):
            name = entry['dll'].split('.')[0] + name
        rows.append(f'    {{0x{slot:08X}u, 0x{lookup:08X}u, {json.dumps(name)}}},')
    header = ('/* Import metadata from the executable used for code generation. */\n'
              'static const struct { uint32_t slot, lookup; const char *name; } compiled_imports[] = {\n' +
              '\n'.join(rows) + '\n};\n')
    output.parent.mkdir(parents=True, exist_ok=True)
    if not output.is_file() or output.read_text() != header:
        output.write_text(header)


if __name__ == '__main__':
    main()
