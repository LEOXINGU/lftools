"""Offline RINEX conversion. Engine paths are resolved by the profile resource manager."""
import json
import math
import re
import tempfile
from datetime import datetime
from pathlib import Path

from .rtcm import detect, reference
from .rinex_io import check, digest, prepare, run

FORMATS = ('auto', 'rinex', 'ubx', 'rtcm3', 'rtcm2', 'nov', 'sbf', 'javad', 'binex',
           'rt17', 'stq', 'sbp', 'hemis', 'nvs', 'unicore', 'tersus')
VERSIONS = ('auto', '3.05', '3.04', '3.03', '3.02', '2.12', '2.11', '2.10')
ALIASES = {'jps': 'javad', 'bnx': 'binex', 'gps': 'nov', 'unc': 'unicore', 'trs': 'tersus'}
NAV = {'n': 'nav', 'g': 'gnav', 'h': 'hnav', 'q': 'qnav', 'l': 'lnav',
       'b': 'cnav', 'i': 'inav'}
META = ('MARKER NAME', 'MARKER NUMBER', 'OBSERVER / AGENCY', 'REC # / TYPE / VERS',
        'ANT # / TYPE', 'APPROX POSITION XYZ', 'ANTENNA: DELTA H/E/N')


def inspect(path, cancel):
    with path.open('rb') as f:
        head = {}
        observables = []
        for i in range(4096):
            row = f.readline(16385)
            if not row or len(row) > 16384:
                raise ValueError('RINEX: END OF HEADER')
            label = row[60:80].strip().decode('ascii', 'replace')
            if i == 0:
                if label != 'RINEX VERSION / TYPE':
                    raise ValueError('RINEX VERSION / TYPE')
                version = row[:9].strip().decode('ascii')
                kind = chr(row[20])
                if not re.fullmatch(r'[234]\.\d{2}', version) or kind not in 'ONGHLJIC':
                    raise ValueError('RINEX: ' + version + ' ' + kind)
            if label == 'END OF HEADER':
                break
            if label in ('SYS / # / OBS TYPES', '# / TYPES OF OBSERV'):
                observables.append(row[:60].decode('ascii', 'replace').rstrip())
            if label in META:
                head[label] = row[:60]
        else:
            raise ValueError('RINEX: END OF HEADER')
        if kind == 'O' and not observables:
            raise ValueError('RINEX: OBS TYPES')
        count = 0
        data = False
        while True:
            row = f.readline(65537)
            if not row:
                break
            if len(row) > 65536:
                raise ValueError('RINEX record')
            check(cancel)
            if kind == 'O':
                if version.startswith('2'):
                    epoch = bool(re.match(rb'^ [ 0-9]\d(?: [ 0-9]\d){4} +\d{1,2}\.\d{7}  [01][ 0-9]{3}', row))
                else:
                    epoch = row.startswith(b'> ') and row[31:32] in (b'0', b'1')
                if epoch:
                    count += 1
                elif count and re.search(rb'\d+\.\d+', row):
                    data = True
            elif re.match(rb'^(?:[A-Z]\d{2}|[ 0-9]\d)\s+\d', row):
                count += 1
                data = True
        if not count or not data:
            raise ValueError('RINEX: 0 OBS/NAV')
    return dict(version=version, type=kind, records=count, observables=observables), head


def metadata(fields):
    updated = {}
    for label, value, widths in (
            ('MARKER NAME', fields.get('marker'), (60,)),
            ('REC # / TYPE / VERS', fields.get('receiver'), (20, 20, 20)),
            ('ANT # / TYPE', fields.get('antenna'), (20, 20))):
        if value:
            parts = value.split('/') if len(widths) > 1 else [value]
            if (len(parts) != len(widths) or not value.isascii() or not value.isprintable()
                    or any(len(p) > w for p, w in zip(parts, widths))):
                raise ValueError(label)
            updated[label] = ''.join(p.ljust(w) for p, w in zip(parts, widths)).encode().ljust(60)
    if fields.get('hen'):
        values = [float(v) for v in fields['hen'].split('/')]
        if len(values) != 3 or not all(math.isfinite(v) and abs(v) < 10000 for v in values):
            raise ValueError('H/E/N')
        updated['ANTENNA: DELTA H/E/N'] = ''.join('%14.4f' % v for v in values).encode().ljust(60)
    return updated


def write_obs(source, dest, fields, cancel):
    # convbin can truncate receiver metadata. Keep the original fixed-width fields.
    pending = fields.copy()
    with source.open('rb') as src, dest.open('xb') as out:
        for line in src:
            label = line[60:80].strip().decode('ascii', 'replace')
            if label in pending:
                line = pending.pop(label) + line[60:]
            if label == 'END OF HEADER':
                for key, value in pending.items():
                    out.write(value + key.encode().ljust(20) + b'\n')
                out.write(line)
                break
            out.write(line)
        for block in iter(lambda: src.read(262144), b''):
            check(cancel)
            out.write(block)


def options(settings):
    args = ['-od', '-os', '-oi', '-ot', '-ol']
    times = {}
    for key, flag in [('start', '-ts'), ('end', '-te'), ('reference', '-tr')]:
        if settings.get(key):
            dt = datetime.strptime(settings[key], '%Y-%m-%d %H:%M:%S')
            times[key] = dt
            args.extend([flag, dt.strftime('%Y/%m/%d'), dt.strftime('%H:%M:%S')])
    if 'start' in times and 'end' in times and times['start'] > times['end']:
        raise ValueError('GPST: start > end')
    interval = settings.get('interval', 0)
    if interval:
        if not 0.001 <= interval <= 86400:
            raise ValueError('Interval')
        tolerance = settings.get('tolerance', 0.005)
        if not 0 < tolerance < interval / 2:
            raise ValueError('0 < tolerance < interval / 2')
        args += ['-ti', str(interval), '-tt', str(tolerance)]
    if settings.get('freq'):
        args += ['-f', str(int(settings['freq']))]
    for system in settings.get('exclude', []):
        if system not in ('G', 'R', 'E', 'C', 'J', 'S', 'I'):
            raise ValueError(system)
        args += ['-y', system]
    return args


def convert(manager, source, output, fmt='auto', version='auto', settings=None,
            progress=lambda n: None):
    settings = dict(settings or {})
    cancel = manager.cancel
    source, output = Path(source), Path(output)
    if fmt not in FORMATS or version not in VERSIONS or not source.is_file():
        raise ValueError(str(source))
    check(cancel)
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(output), prefix='.rinex-') as tmp:
        work = Path(tmp)
        result = work / 'result'
        result.mkdir()
        log = result / 'conversion.log'
        log.write_text('LFTools RINEX\n', encoding='utf8')
        info = dict(input=source.name, input_sha256=digest(source, cancel),
                    catalog=manager.commit, settings=settings, engines={}, warnings=[], files={})
        def engine(key, command):
            manual = key == 'rtklib-ex' and settings.get('manual')
            try:
                pair = manager.manual_rtklib() if manual else manager.external(key)
                if not pair:
                    raise ValueError(key)
                exe = pair[command]
            except (OSError, ValueError, KeyError) as exc:
                raise ValueError('GNSS > lftools:resources — ' + key + ' / ' + command) from exc
            info['engines'][command] = dict(sha256=digest(exe, cancel),
                version='manual' if manual else manager.engine_entry(key)['version'])
            return exe

        path, name, layers = prepare(source, work, cancel)
        info['compression'] = layers
        progress(15)
        with path.open('rb') as f:
            first = f.readline(128)
        compact = b'CRINEX VERS' in first
        if compact:
            layers.append('Hatanaka')
            restored = work / 'restored.obs'
            if restored.exists():
                raise FileExistsError(restored)
            run(engine('rnxcmp', 'crx2rnx'), [], work, log, cancel, path, restored)
            path = restored
        elif re.search(r'(?i)\.(?:crx|\d\dd)$', name):
            raise ValueError('CRINEX VERS')
        if compact or b'RINEX VERSION / TYPE' in first:
            fmt = 'rinex'
        elif fmt == 'auto':
            ext = Path(name).suffix.lower()[1:]
            fmt = ALIASES.get(ext, ext)
            if fmt.startswith('rtcm') or fmt not in FORMATS[2:]:
                fmt = detect(path)
        if fmt.startswith('rtcm'):
            settings['reference'], info['reference_source'] = reference(
                fmt, settings, name, path, source, cancel)
        info['format'] = fmt
        stem = re.sub(r'[^\w.-]', '_', Path(name).stem)[:75].strip('.') or 'GNSS'
        fields = metadata(settings)
        args = options(settings)
        filtering = any(settings.get(k) for k in ('interval', 'start', 'end', 'freq', 'exclude'))
        original = {}
        before = None
        if fmt == 'rinex':
            before, original = inspect(path, cancel)
            info['source_rinex'] = before
            if version == 'auto':
                version = before['version']
        elif version == 'auto':
            version = VERSIONS[1]
        direct = before and version == before['version'] and not filtering
        progress(35)
        products = {}
        if direct:
            if before['type'] != 'O' and fields:
                raise ValueError('NAV: OBS metadata')
            suffix = 'obs' if before['type'] == 'O' else 'nav'
            products[suffix] = path
        else:
            if before and (before['type'] != 'O' or before['version'].startswith('4')
                           or version not in VERSIONS[1:]):
                raise ValueError('RINEX 4 / NAV: Auto')
            if before:
                info['warnings'].append('RINEX_REENCODE')
            if version.startswith('2'):
                info['warnings'].append('RINEX2')
            suffixes = {'o': 'obs', **(NAV if version.startswith('2') else {'n': 'nav'})}
            argv = ['-r', fmt, '-v', version] + args
            for flag, suffix in suffixes.items():
                argv += ['-' + flag, 'converted.' + suffix]
            run(engine('rtklib-ex', 'convbin'), argv + [path.name], work, log, cancel)
            for suffix in suffixes.values():
                candidate = work / ('converted.' + suffix)
                if candidate.is_file() and candidate.stat().st_size:
                    products[suffix] = candidate
            if 'obs' not in products and (not products or before or filtering or fields):
                raise ValueError('convbin: 0 OBS')
        progress(80)
        for suffix, raw in products.items():
            dest = result / (stem + '.' + suffix)
            obs = suffix == 'obs'
            if obs and (fields or (original and not direct)):
                write_obs(raw, dest, {**original, **fields}, cancel)
            else:
                raw.rename(dest)
            details, header = inspect(dest, cancel)
            if details['version'] != version or obs != (details['type'] == 'O'):
                raise ValueError('RINEX: ' + dest.name)
            if obs and before and before['records'] != details['records']:
                info['warnings'].append('EPOCH_COUNT')
            details['sha256'] = digest(dest, cancel)
            info['files'][dest.name] = details
        if not any(d['type'] != 'O' for d in info['files'].values()):
            info['warnings'].append('NO_NAV')
        with log.open('ab') as f:
            f.write(('\n' + '\n'.join(info['warnings']) + '\n').encode())
        (result / 'report.json').write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding='utf8')
        check(cancel)
        target = output / (stem + '_RINEX_' + work.name[7:])
        if target.exists():
            raise FileExistsError(str(target))
        result.rename(target)
        progress(100)
        return target, info

