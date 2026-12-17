"""Daily navigation, IGS and ESA products for static processing."""
import gzip
import hashlib
import os
import re
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

from .resource_manager import _safe, _check, CHUNK

BKG = 'https://igs.bkg.bund.de/root_ftp/IGS/'
ESA = 'https://navigation-office.esa.int/products/'
GFZ = 'https://isdc-data.gfz.de/gnss/products/'
CODE = 'https://www.aiub.unibe.ch/download/CODE_MGEX/CODE/'
CODE_INDEX = 'https://code.aiub.unibe.ch/s3_script/aiub_s3_bucket_listing.php?path=CODE_MGEX%2FCODE%2F'
ANTEX = 'https://files.igs.org/pub/station/general/igs20.atx'
LIMIT = 160 * 1024 * 1024


def validate(path, kind, start, end, cancel):
    with path.open('rb') as f:
        header = f.readline(1024)
        if kind == 'nav':
            if b'RINEX VERSION / TYPE' not in header or header[20:21] != b'N' or float(header[:9]) >= 4:
                raise ValueError('RINEX NAV GPS 2/3')
            return
        if kind == 'atx':
            f.seek(max(0, path.stat().st_size - 1024))
            if b'ANTEX VERSION' not in header or b'END OF ANTENNA' not in f.read():
                raise ValueError('ANTEX')
            return
        orbit = kind == 'sp3'
        if (orbit and not header.startswith(b'#')) or (not orbit and b'RINEX VERSION' not in header):
            raise ValueError(kind)
        epochs = set()
        satellites = False
        for i, line in enumerate(f):
            if not i % 2048:
                _check(cancel)
            if orbit and line.startswith(b'P') and line[1:2] in (b'G', b'R', b'E', b'C', b'J'):
                satellites = True
            if line.startswith(b'* ' if orbit else b'AS '):
                fields = line[1 if orbit else 6:].split()
                epochs.add(datetime(*map(int, fields[:5]), int(float(fields[5]))))
        times = sorted(epochs)
        if (orbit and not satellites) or len(times) < (11 if orbit else 2) or times[0] > start or times[-1] < end:
            raise ValueError(kind.upper() + ': GPST coverage')
        for a, b in zip(times, times[1:]):
            if a < end and b > start and (b-a).total_seconds() > (900 if orbit else 300):
                raise ValueError(kind.upper() + ': gap')


def obtain(manager, start, end, local, offline, fetch, notify, work, orbit='auto', systems='G', need_receiver=False):
    """Stage only checked files. Never replace a missing precise pair by BRDC."""
    cancel = manager.cancel
    cache = manager.profile
    for part in ('lftools-resources', 'products', start.strftime('%Y-%j')):
        cache /= part
        _safe(cache)
        if not offline:
            cache.mkdir(exist_ok=True)
    origins = {}

    def stage(kind, path=None, url=None, prefix="data", bounds=None):
        lo, hi = bounds or (start, end)
        dest = work / (prefix + '.' + kind)
        if path:
            path = Path(path)
            origin = path.name
        else:
            parent = cache.parent if kind == 'atx' else cache
            if prefix == 'next':
                parent = cache.parent / lo.strftime('%Y-%j')
                _safe(parent)
                if not offline:
                    parent.mkdir(exist_ok=True)
            name = url.split('/')[-1]
            path = parent / (name[:-3] if name.endswith('.gz') else name)
            _safe(path)
            origin = url
            if not path.is_file():
                if offline:
                    raise FileNotFoundError(path.name)
                notify(url)
                with tempfile.TemporaryDirectory(dir=cache) as tmp:
                    raw = Path(tmp) / 'raw'
                    with raw.open('wb') as f:
                        for chunk in fetch(url, LIMIT):
                            _check(cancel)
                            f.write(chunk)
                            if f.tell() > LIMIT:
                                raise ValueError('HTTP size')
                    ready = Path(tmp) / 'ready'
                    copy(raw, ready, url.endswith('.gz'))
                    validate(ready, kind, lo, hi, cancel)
                    os.replace(ready, path)
        sha = copy(path, dest, path.suffix.lower() == '.gz')
        validate(dest, kind, lo, hi, cancel)
        origins[kind if prefix == 'data' else prefix + '_' + kind] = dict(source=origin, sha256=sha)

    def copy(src, dst, compressed):
        digest = hashlib.sha256()
        with (gzip.open if compressed else open)(src, 'rb') as f, dst.open('wb') as g:
            while True:
                _check(cancel)
                block = f.read(CHUNK)
                if not block:
                    return digest.hexdigest()
                digest.update(block)
                g.write(block)
                if g.tell() > LIMIT:
                    raise ValueError('GNSS size')

    day = start.strftime('%Y%j')
    nav_url = BKG + 'BRDC/{}/{}/BRDC00IGS_R_{}0000_01D_MN.rnx.gz'.format(day[:4], day[4:], day)
    if orbit == 'broadcast':
        stage('nav', local.get('nav'), nav_url)
        if local.get('atx'):
            stage('atx', local['atx'])
        return origins
    if orbit in ('auto','local') and bool(local.get('sp3')) != bool(local.get('clk')):
        raise ValueError('SP3 + CLK')
    if orbit == 'local' and not local.get('sp3'):
        raise ValueError('SP3 + CLK')
    if local.get('sp3') and orbit in ('auto', 'local'):
        for kind in ('sp3', 'clk'):
            stage(kind, local[kind])
    else:
        series = {'code':'COD0MGX', 'gfz':'GFZ0OPS', 'igs':'IGS0OPS',
                  'esa':'ESA0OPS'}.get(orbit, 'IGS0OPS' if systems == 'G' else 'ESA0OPS')

        def directory(date, category):
            week_id = (date - datetime(1980, 1, 6)).days // 7
            if series == 'COD0MGX':
                return CODE + str(date.year) + '/'
            if series == 'GFZ0OPS':
                return GFZ + ('final' if category == 'FIN' else 'rapid') + '/w{}/'.format(week_id)
            return (ESA + 'gnss-products/' if series == 'ESA0OPS' else BKG + 'products/') + str(week_id) + '/'

        def pair(names, category):
            prefix = series + category + '_' + day + r'0000_01D_'
            matches = sorted(n for n in names if re.fullmatch(prefix + r'\d{2}[MS]_(ORB\.SP3|CLK\.CLK)\.gz', n))
            sp3 = next((n for n in matches if n.endswith('.SP3.gz')), None)
            clk = next((n for n in matches if n.endswith('.CLK.gz')), None)
            if sp3 and clk:
                return sp3, clk

        names = [p.name + '.gz' for p in cache.glob(series + '*')]
        files = pair(names, 'FIN') or pair(names, 'RAP')
        if not files and not offline:
            for category in ('FIN', 'RAP'):
                index = CODE_INDEX + str(start.year) if series == 'COD0MGX' else directory(start, category)
                notify(index)
                try:
                    html = b''.join(fetch(index, 8000000)).decode('ascii', 'ignore')
                except ValueError as error:
                    if str(error) == 'HTTP 404' and category == 'FIN' and series == 'GFZ0OPS':
                        continue
                    raise
                names = [n.split('/')[-1] for n in re.findall(r'href="([^"]+)"', html)]
                files = pair(names, 'FIN') or pair(names, 'RAP')
                if files or series != 'GFZ0OPS':
                    break
        if not files:
            raise ValueError(series[:3] + ' SP3 + CLK: ' + day)
        category = files[0][7:10]
        base = directory(start, category)
        notify(files[0] + ' + ' + files[1])
        midnight = start.replace(hour=0, minute=0, second=0)
        tomorrow = midnight + timedelta(days=1)
        for kind, name in zip(('sp3', 'clk'), files):
            resolution = name.split('_')[3]
            step = timedelta(seconds=int(resolution[:2]) * (60 if resolution[-1] == 'M' else 1))
            limit = tomorrow - step
            stage(kind, url=base + name, bounds=(min(start, limit), min(end, limit)))
            if end > limit:
                # Keep the same analysis series across the GPST day/week boundary.
                following = name.replace('_' + day, '_' + tomorrow.strftime('%Y%j'))
                stage(kind, url=directory(tomorrow, category) + following,
                      prefix='next', bounds=(tomorrow, tomorrow + step))
    stage('nav', local.get('nav'), nav_url)
    antenna = ANTEX
    with (work / 'data.sp3').open('rb') as f:
        pcv = re.search(rb'PCV:ESA23_(\d{4})', f.read(4096))
    if pcv:
        antenna = ESA + 'metadata/esa23_' + pcv[1].decode() + '.atx'
    stage('atx', local.get('atx'), antenna)
    if pcv and need_receiver and not local.get('atx'):
        stage('atx', url=ANTEX, prefix='receiver')
    return origins
