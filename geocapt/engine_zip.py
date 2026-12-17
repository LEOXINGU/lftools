"""Extract only explicitly supported CLI files; never use paths from ZIP entries."""
import hashlib
import stat
import zipfile


def native(header, target):
    if target == 'windows-x64':
        offset = int.from_bytes(header[60:64], 'little')
        return (header[:2] == b'MZ' and header[offset:offset+6] == b'PE\0\0\x64\x86'
                and header[offset+24:offset+26] == b'\x0b\x02')
    if target.startswith('linux-'):
        return (header[:6] == b'\x7fELF\x02\x01' and
                int.from_bytes(header[18:20], 'little') == (62 if target.endswith('x64') else 183))
    if target.startswith('macos-'):
        return (header[:4] == bytes.fromhex('cffaedfe') and
                int.from_bytes(header[4:8], 'little') == (0x1000007 if target.endswith('x64') else 0x100000c))
    return False


def unpack(source, dest, commands, target, pinned, check):
    names = {n.lower(): n for n in commands}
    for name in ('LICENSE.txt', 'NOTICE.txt', 'PROVENANCE.json'):
        names[name.lower()] = name
    hashes = {}
    with zipfile.ZipFile(source) as z:
        if len(z.infolist()) > 4096:
            raise ValueError('ZIP entries')
        selected = {}
        for item in z.infolist():
            check()
            parts = item.filename.rstrip('/').split('/')
            mode = stat.S_IFMT(item.external_attr >> 16)
            if ('\\' in item.filename or ':' in item.filename or
                    any(p in ('', '.', '..') for p in parts) or
                    mode not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError('ZIP path')
            name = names.get(parts[-1].lower())
            if not name or item.is_dir():
                continue
            if (name in selected or item.flag_bits & 1 or
                    item.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) or
                    item.file_size > (32 if name in commands else 2) * 1024 * 1024):
                raise ValueError('ZIP: ' + name)
            selected[name] = item
        if not set(commands).issubset(selected):
            raise ValueError('ZIP: ' + ', '.join(commands))
        if len({selected[n].filename.rpartition('/')[0] for n in commands}) != 1:
            raise ValueError('ZIP: mixed folders')
        for name, item in selected.items():
            check()
            path = dest / name
            h = hashlib.sha256()
            with z.open(item) as stream, path.open('xb') as out:
                while True:
                    check()
                    data = stream.read(262144)
                    if not data:
                        break
                    h.update(data)
                    out.write(data)
            if name in commands:
                with path.open('rb') as f:
                    if not native(f.read(65536), target):
                        raise ValueError(target + ': ' + name)
                hashes[name] = h.hexdigest()
                if pinned and hashes[name] != commands[name]:
                    raise ValueError('SHA-256: ' + name)
                path.chmod(0o755)
    return hashes
