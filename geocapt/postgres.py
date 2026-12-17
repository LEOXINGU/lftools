"""PostgreSQL client invocations. No shell, global chdir or persistent SQL scripts."""
from pathlib import Path
import os
import re
from .process import execute
import tempfile


def identifier(name):
    name = name.strip()
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]*", name) or len(name) > 63:
        raise ValueError("PostgreSQL identifier: " + name)
    return name


def executable(version, name):
    if not re.fullmatch(r'[0-9]+(?:[.][0-9]+)?',version) or name not in ('pg_dump','psql','raster2pgsql'):
        raise ValueError('PostgreSQL client')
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
    if backup is not None:
        cmd = [executable(version,'pg_dump'),'-Fp','-C',*common,'-f',backup,'--',database]
        return execute(cmd[0],cmd[1:])
    cmd = [executable(version,'psql'),'-X','-v','ON_ERROR_STOP=1',*common,'-d',database]
    if raster:
        # Do not apply partial SQL if raster2pgsql fails.
        with tempfile.TemporaryDirectory(prefix='lftools-pg-') as directory:
            script = Path(directory) / 'raster.sql'
            status = execute(executable(version,'raster2pgsql'), raster, stdout=script)
            if status:
                return status
            return execute(cmd[0],cmd[1:],stdin=script)
    if restore is not None:
        cmd += ['-f',restore]
    else:
        for statement in sql:
            cmd += ['-c',statement]
    return execute(cmd[0],cmd[1:])
