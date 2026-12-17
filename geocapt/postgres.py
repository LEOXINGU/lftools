"""PostgreSQL client invocations. No shell, global chdir or persistent SQL scripts."""
from pathlib import Path
import os
import re
import subprocess
import tempfile


def identifier(name):
    name = name.strip()
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]*", name) or len(name) > 63:
        raise ValueError("PostgreSQL identifier: " + name)
    return name


def executable(version, name):
    folders = [f"{drive}:/Program Files{suffix}/PostgreSQL/{version}/bin"
               for suffix in (' (x86)', '') for drive in ('C','D')] if os.name == 'nt' else [
                   f"/Library/PostgreSQL/{version}/bin", f"/usr/lib/postgresql/{version}/bin"]
    for folder in folders:
        path = Path(folder) / (name + ('.exe' if os.name == 'nt' else ''))
        if path.is_file():
            return str(path)
    raise FileNotFoundError(f"PostgreSQL {version}: {name}")


def run(version, user, host, port, database='postgres', *, sql=None, restore=None,
        backup=None, raster=None):
    if not database or '=' in database or '://' in database:
        raise ValueError('PostgreSQL database')
    common = ['-U',user,'-h',host]
    if port:
        common += ['-p',str(int(port))]
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    if backup is not None:
        cmd = [executable(version,'pg_dump'),'-Fp','-C',*common,'-f',backup,'--',database]
        return subprocess.run(cmd, shell=False, creationflags=flags).returncode
    cmd = [executable(version,'psql'),'-X','-v','ON_ERROR_STOP=1',*common,'-d',database]
    if raster:
        # Do not apply partial SQL if raster2pgsql fails.
        with tempfile.TemporaryFile() as stream:
            status = subprocess.run([executable(version,'raster2pgsql'), *raster],
                                    shell=False, stdout=stream, creationflags=flags).returncode
            if status:
                return status
            stream.seek(0)
            return subprocess.run(cmd, shell=False, stdin=stream, creationflags=flags).returncode
    if restore is not None:
        cmd += ['-f',restore]
    else:
        for statement in sql:
            cmd += ['-c',statement]
    return subprocess.run(cmd, shell=False, creationflags=flags).returncode
