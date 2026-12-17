"""Versioned data installations. No QGIS imports, downloads or startup writes."""
import hashlib
import json
import os
import platform
import re
import stat
import tempfile
from pathlib import Path

BASE = 'https://github.com/LEOXINGU/lftools-resources/releases/download/'
CHUNK = 256 * 1024


class Cancelled(Exception):
    pass


def _safe(path):
    # Also reject Windows junctions, including dangling links.
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 1024:
        raise ValueError('Link: ' + str(path))


def _file(folder, name):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', name):
        raise ValueError(name)
    path = folder / name
    _safe(path)
    if path.exists() and not path.is_file():
        raise ValueError(str(path))
    return path


def _blocks(path):
    with path.open('rb') as stream:
        while True:
            data = stream.read(CHUNK)
            if not data:
                return
            yield data


def _check(cancel):
    if cancel():
        raise Cancelled()


def _matches(path, digest, cancel, size=None):
    if not path.is_file() or (size is not None and path.stat().st_size != size):
        return False
    h = hashlib.sha256()
    for block in _blocks(path):
        _check(cancel)
        h.update(block)
    return h.hexdigest() == digest


class ResourceManager:
    def __init__(self, profile, cancel=lambda: False):
        self.profile = Path(profile).resolve()
        self.cancel = cancel
        catalog = json.loads(Path(__file__).with_name('resource_catalog.json').read_bytes())
        self.commit = catalog['commit']
        self.entries = catalog['resources']

    @staticmethod
    def native_target():
        system = platform.system().lower()
        system = {'darwin': 'macos'}.get(system, system)
        machine = platform.machine().lower()
        cpu = {'amd64': 'x64', 'x86_64': 'x64', 'aarch64': 'arm64',
               'arm64': 'arm64'}.get(machine, machine)
        return '{}-{}'.format(system, cpu)

    def engine_entry(self, engine):
        if engine not in ('rtklib-ex', 'rnxcmp'):
            raise ValueError(engine)
        return self.entries.get(engine + '-' + self.native_target())

    def _engine_paths(self, engine, create=False):
        entry = self.engine_entry(engine)
        if not entry:
            raise ValueError(self.native_target())
        root = self.profile / 'lftools-resources'
        config = root / 'config'
        for part in (root, config):
            _safe(part)
            if create:
                part.mkdir(exist_ok=True)
        target = self.native_target()
        default = root / 'bin' / engine / entry['version'] / target
        config_file = _file(config, '{}-{}-{}.json'.format(engine, entry['version'], target))
        return default, config_file

    def prepare_engine_folder(self, engine):
        """Create only the managed destination in the current QGIS profile."""
        default, _ = self._engine_paths(engine)
        path = self.profile
        for part in default.relative_to(self.profile).parts:
            path = path / part
            _safe(path)
            path.mkdir(exist_ok=True)
        return default

    def engine_folder(self, engine):
        default, config = self._engine_paths(engine)
        if config.is_file():
            try:
                saved = Path(json.loads(config.read_bytes())['folder'])
                if saved.is_absolute():
                    return saved
            except (ValueError, KeyError, TypeError):
                pass
        return default

    def configure_engine(self, engine, folder):
        """Store a verified installation or an empty future destination, never run binaries."""
        folder = Path(folder)
        if not folder.is_absolute() or '..' in folder.parts:
            raise ValueError(str(folder))
        _safe(folder)
        entry = self.engine_entry(engine)
        if not entry or (folder.exists() and not folder.is_dir()):
            raise ValueError(str(folder))
        default, _ = self._engine_paths(engine)
        if folder == default:
            self.prepare_engine_folder(engine)
        files = [_file(folder, n) for n in entry['commands']]
        if not any(p.exists() for p in files):
            verified = False
        else:
            self.external(engine, folder)
            verified = True
        _check(self.cancel)
        if folder == self.engine_folder(engine):
            return verified
        _, config = self._engine_paths(engine, create=True)
        with tempfile.TemporaryDirectory(dir=str(config.parent)) as tmp:
            new = Path(tmp) / 'location.json'
            new.write_text(json.dumps({'folder': str(folder)}), encoding='utf8')
            os.replace(new, config)
        return verified

    def external(self, engine, folder=None):
        """Always recheck both native binaries before returning their paths."""
        entry = self.engine_entry(engine)
        if not entry:
            raise ValueError(self.native_target())
        folder = Path(folder) if folder is not None else self.engine_folder(engine)
        _safe(folder)
        result = {}
        for name, digest in entry['commands'].items():
            path = _file(folder, name)
            if not path.is_file():
                raise FileNotFoundError(str(path))
            if not _matches(path, digest, self.cancel) or not os.access(path, os.X_OK):
                raise ValueError('SHA-256 / permissions: ' + name)
            result[path.stem] = path
        return result

    def install_engine(self, engine, *, fetch=None, archive=None, force=False,
                       progress=lambda n: None):
        """Install a pinned release or a user-selected RTKLIB ZIP. Never execute files."""
        import zipfile
        from .engine_zip import unpack

        _check(self.cancel)
        entry = self.engine_entry(engine)
        if not entry:
            raise ValueError(self.native_target())
        asset = entry['files'][0]
        if archive is None and not force:
            try:
                self.external(engine)
                return 'cached', self.engine_folder(engine), None
            except (ValueError, OSError):
                pass
        base = self.prepare_engine_folder(engine)
        if archive is None:
            if fetch is None or asset['url'] != BASE + entry['release'] + '/' + asset['name']:
                raise ValueError(asset['name'])
            limit = asset['size']
            blocks = fetch(asset['url'], limit)
        else:
            archive = Path(archive)
            _safe(archive)
            if archive.suffix.lower() != '.zip' or not archive.is_file():
                raise ValueError(str(archive))
            limit = 128 * 1024 * 1024
            blocks = _blocks(archive)
        with tempfile.TemporaryDirectory(dir=str(base), prefix='pending-') as tmp:
            source = Path(tmp) / 'input.zip'
            h = hashlib.sha256()
            count = 0
            with source.open('xb') as out:
                for block in blocks:
                    _check(self.cancel)
                    count += len(block)
                    if count > limit:
                        raise ValueError('ZIP size')
                    h.update(block)
                    out.write(block)
                    progress(min(90, 90 * count / limit))
            digest = h.hexdigest()
            pinned = count == asset['size'] and digest == asset['sha256']
            if not pinned and (archive is None or engine != 'rtklib-ex'):
                raise ValueError('SHA-256: ' + asset['name'])
            stage = Path(tmp) / 'files'
            stage.mkdir()
            try:
                hashes = unpack(source, stage, entry['commands'], self.native_target(),
                                pinned, lambda: _check(self.cancel))
            except (zipfile.BadZipFile, NotImplementedError, EOFError) as exc:
                raise ValueError('ZIP: ' + str(exc)) from exc
            if pinned:
                self.external(engine, stage)
            receipt = dict(engine=engine, archive_sha256=digest, commands=hashes,
                           version=entry['version'] if pinned else None,
                           catalog=self.commit if pinned else None,
                           source=asset['url'] if pinned else archive.name)
            (stage / 'receipt.json').write_text(json.dumps(receipt, indent=2), encoding='utf8')
            if not pinned:
                base = self.profile / 'lftools-resources' / 'bin' / engine / 'manual'
                _safe(base)
                base.mkdir(exist_ok=True)
                base = base / self.native_target()
                _safe(base)
                base.mkdir(exist_ok=True)
            dest = base / ('data-' + Path(tmp).name[8:])
            _check(self.cancel)
            stage.rename(dest)
            if pinned:
                self.configure_engine(engine, dest)
            else:
                # Keep the untrusted alternative separate from the pinned resolver.
                _, config = self._engine_paths(engine, create=True)
                pointer = _file(config.parent, 'rtklib-manual-' + self.native_target() + '.json')
                new = Path(tmp) / 'manual.json'
                new.write_text(json.dumps(dict(folder=str(dest), **receipt)), encoding='utf8')
                os.replace(new, pointer)
            progress(100)
            return ('installed' if pinned else 'manual'), dest, digest

    def manual_rtklib(self):
        """Resolve the explicitly imported alternative, distinct from the catalog."""
        _, config = self._engine_paths('rtklib-ex')
        target = self.native_target()
        pointer = _file(config.parent, 'rtklib-manual-' + target + '.json')
        if not pointer.exists():
            return None
        record = json.loads(pointer.read_bytes())
        folder = Path(record['folder'])
        root = self.profile / 'lftools-resources' / 'bin' / 'rtklib-ex' / 'manual' / target
        if folder.parent != root:
            raise ValueError('RTKLIB folder')
        _safe(folder)
        result = {}
        for name in self.engine_entry('rtklib-ex')['commands']:
            path = _file(folder, name)
            if not _matches(path, record['commands'][name], self.cancel) or not os.access(path, os.X_OK):
                raise ValueError('SHA-256: ' + name)
            result[path.stem] = path
        return result

    def _base(self, key, create=False):
        entry = self.entries[key]
        if entry['category'] not in ('vertical', 'magnetic'):
            raise ValueError(key)
        path = self.profile
        for part in ('lftools-resources', 'models', entry['category'], key, entry['version']):
            if not re.fullmatch(r'[a-z0-9][a-z0-9_.-]*', part):
                raise ValueError(part)
            path = path / part
            _safe(path)
            if create:
                path.mkdir(exist_ok=True)
        return path

    def locate(self, key, external=None):
        """Return a verified group of files, or None for incomplete/corrupt data."""
        base = self._base(key)
        if external is None:
            pointer = _file(base, 'current')
            if not pointer.exists() or pointer.stat().st_size > 80:
                return None
            name = pointer.read_bytes()
            if not re.fullmatch(rb'data-[a-z0-9_]+', name):
                return None
            folder = base / name.decode('ascii')
        else:
            folder = Path(external)
        _safe(folder)
        paths = []
        for f in self.entries[key]['files']:
            path = _file(folder, f['name'])
            if not _matches(path, f['sha256'], self.cancel, f['size']):
                return None
            paths.append(path)
        return paths

    def installed_models(self, category=None):
        """Return verified model IDs and paths. Run off the UI thread for large grids."""
        if category not in (None, 'vertical', 'magnetic'):
            raise ValueError(category)
        models = {}
        for key, item in self.entries.items():
            if item['category'] not in ('vertical', 'magnetic'):
                continue
            if category and category != item['category']:
                continue
            _check(self.cancel)
            try:
                paths = self.locate(key)
            except (ValueError, OSError):
                continue
            if paths:
                models[key] = paths
        return models

    def install(self, key, *, offline=None, fetch=None, force=False, progress=lambda n: None):
        """Publish an entire model with one pointer swap. Keep the prior generation."""
        _check(self.cancel)
        if not force and self.locate(key):
            return False
        base = self._base(key, True)
        entry = self.entries[key]
        if offline is not None:
            offline = Path(offline)
            _safe(offline)
        elif fetch is None:
            raise ValueError('No source')
        total = sum(f['size'] for f in entry['files'])
        done = 0
        with tempfile.TemporaryDirectory(dir=str(base), prefix='pending-') as tmp:
            stage = Path(tmp) / 'files'
            stage.mkdir()
            for f in entry['files']:
                _check(self.cancel)
                name = f['name']
                dest = _file(stage, name)
                url = BASE + entry['release'] + '/' + name
                if f['url'] != url or not name.endswith(('.COF', '.tif')):
                    raise ValueError(name)
                blocks = (_blocks(_file(offline, name)) if offline is not None
                          else fetch(url, f['size']))
                h = hashlib.sha256()
                count = 0
                with dest.open('xb') as stream:
                    for block in blocks:
                        _check(self.cancel)
                        count += len(block)
                        if count > f['size']:
                            raise ValueError('Size: ' + name)
                        h.update(block)
                        stream.write(block)
                        progress(100 * (done + count) / total)
                if count != f['size'] or h.hexdigest() != f['sha256']:
                    raise ValueError('SHA-256: ' + name)
                done += count
            (stage / 'receipt.json').write_text(json.dumps(
                dict(commit=self.commit, id=key, version=entry['version'], files=entry['files']),
                indent=2), encoding='utf8')
            pointer = _file(base, 'current')
            new = Path(tmp) / 'current'
            generation = 'data-' + Path(tmp).name.split('-', 1)[1]
            new.write_bytes(generation.encode('ascii'))
            _check(self.cancel)
            stage.rename(base / generation)
            os.replace(new, pointer)
        return True
