"""Bounded local containers and cancellable CLI execution for GNSS conversion."""
import gzip
import hashlib
import os
import re
import stat
import subprocess
import time
import zipfile
from pathlib import Path
from .resource_manager import Cancelled

LIMIT = 8 * 1024**3
BLOCK = 256 * 1024


def check(cancel):
    if cancel():
        raise Cancelled()


def digest(path, cancel):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(BLOCK), b''):
            check(cancel)
            h.update(chunk)
    return h.hexdigest()


def uncompress(stream, cancel):
    """Decode Unix compress (.Z). Width changes and CLEAR align to eight-code groups."""
    flags = stream.read(3)
    if len(flags) != 3 or flags[:2] != b'\x1f\x9d' or flags[2] & 0x60:
        raise ValueError('Invalid .Z')
    bits = flags[2] & 31
    if not 9 <= bits <= 16:
        raise ValueError('Invalid .Z')
    clear = bool(flags[2] & 128)
    first = 257 if clear else 256
    prefix = [0] * (1 << bits)
    suffix = bytearray(1 << bits)
    width, free, prev = 9, first, None
    out = bytearray()
    while True:
        check(cancel)
        raw = stream.read(width)
        if not raw:
            break
        number = int.from_bytes(raw, 'little')
        for _ in range(len(raw) * 8 // width):
            code = number & ((1 << width) - 1)
            number >>= width
            if clear and code == 256:
                width, free, prev = 9, first, None
                break
            if code > free or (prev is None and code > 255):
                raise ValueError('Invalid .Z code')
            node = prev if code == free else code
            stack = bytearray()
            while node >= 256:
                stack.append(suffix[node])
                node = prefix[node]
            out.append(node)
            out.extend(reversed(stack))
            if code == free:
                out.append(node)
            if prev is not None and free < len(prefix):
                prefix[free], suffix[free] = prev, node
                free += 1
            prev = code
            if free == (1 << width) and width < bits:
                width += 1
                break
        if len(out) >= BLOCK:
            yield out
            out = bytearray()
    if out:
        yield out


def copy_data(stream, path, cancel, unix=False):
    chunks = uncompress(stream, cancel) if unix else iter(lambda: stream.read(BLOCK), b'')
    with path.open('xb') as dst:
        for chunk in chunks:
            check(cancel)
            if dst.tell() + len(chunk) > LIMIT:
                raise ValueError('8 GiB')
            dst.write(chunk)
        if not dst.tell():
            raise ValueError('Empty input')


def prepare(source, work, cancel):
    # Never use archive paths as write destinations or pass user filenames to convbin.
    name = source.name
    layers = []
    for i in range(3):
        with source.open('rb') as f:
            magic = f.read(4)
            f.seek(0)
            dest = work / ('input%d.dat' % i)
            if magic == b'PK\x03\x04':
                with zipfile.ZipFile(f) as z:
                    files = [m for m in z.infolist() if not m.is_dir()
                             and not m.filename.startswith('__MACOSX/')]
                    if len(files) != 1:
                        raise ValueError('ZIP: 1 file')
                    m = files[0]
                    if (m.file_size > LIMIT or m.flag_bits & 1 or
                            m.compress_type not in (0, 8) or
                            stat.S_IFMT(m.external_attr >> 16) not in (0, stat.S_IFREG) or
                            re.search(r'(^/|\\|:|(^|/)\.\.(/|$))', m.filename)):
                        raise ValueError('ZIP')
                    with z.open(m) as member:
                        copy_data(member, dest, cancel)
                    name = Path(m.filename).name
                    layers.append('ZIP')
            elif magic[:2] in (b'\x1f\x8b', b'\x1f\x9d'):
                if magic[1] == 139:
                    with gzip.GzipFile(fileobj=f) as g:
                        copy_data(g, dest, cancel)
                    layers.append('gzip')
                else:
                    copy_data(f, dest, cancel, unix=True)
                    layers.append('compress')
                name = re.sub(r'(?i)\.(gz|z)$', '', name)
            else:
                if i == 0:
                    copy_data(f, dest, cancel)
                    source = dest
                return source, name, layers
        source = dest
    raise ValueError('Nested archives')


def _too_large(path):
    try:
        return path.stat().st_size > LIMIT
    except FileNotFoundError:
        # convbin removes empty navigation files while exiting.
        return False


def run(exe, args, work, log, cancel, stdin=None, stdout=None):
    check(cancel)
    with log.open('ab') as errors:
        errors.write(('\n' + exe.name + ' ' + ' '.join(args) + '\n').encode())
        errors.flush()
        with subprocess.Popen([str(exe), *args], cwd=str(work), shell=False,
                              stdin=stdin or subprocess.DEVNULL, stdout=stdout or errors,
                              stderr=errors, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)) as proc:
            start = time.monotonic()
            try:
                while proc.poll() is None:
                    check(cancel)
                    if time.monotonic() - start > 3600:
                        raise TimeoutError(exe.name)
                    if log.stat().st_size > 128 * 1024**2 or any(
                            _too_large(p) for p in work.glob('*')):
                        raise ValueError('Output size')
                    time.sleep(0.15)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
    check(cancel)
    if proc.returncode:
        with log.open('rb') as f:
            f.seek(max(0, log.stat().st_size - 400))
            raise ValueError('{} ({}): {}'.format(exe.name, proc.returncode,
                                                  f.read().decode('utf8', 'replace').strip()))

