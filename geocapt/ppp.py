"""Static GPS and optional additional constellations with RTKLIB-EX."""
import csv
import json
import math
import re
import tempfile
from datetime import datetime
from pathlib import Path

from .ppp_products import obtain
from .ppp_signals import select_frequency
from .ppp_frames import coordinates, sp3_frame
from .rinex_io import check, digest, run


def session(obs, cancel):
    first = last = None
    ant = ''
    hen = [0., 0., 0.]
    with obs.open('rb') as f:
        line = f.readline(1024)
        if line[20:21] != b'O' or b'RINEX VERSION' not in line or not 2 <= float(line[:9]) < 4:
            raise ValueError('RINEX OBS 2/3')
        modern = float(line[:9]) >= 3
        for i, line in enumerate(f):
            if i > 10000:
                raise ValueError('RINEX header')
            key = line[60:].strip()
            if key == b'END OF HEADER':
                break
            if key == b'ANT # / TYPE':
                ant = line[20:40].decode('ascii', 'replace').strip()
            if key == b'ANTENNA: DELTA H/E/N':
                hen = list(map(float, line[:42].split()))
            if key == b'TIME OF FIRST OBS' and line[48:51].strip() not in (b'', b'GPS'):
                raise ValueError('GPST')
        for i, line in enumerate(f):
            if i % 4096 == 0:
                check(cancel)
            if modern:
                if not line.startswith(b'>') or line[31:32] not in (b'0', b'1'):
                    continue
                parts = line[1:30].split()
            else:
                if line[28:29] not in (b'0', b'1') or not re.match(rb'^ [ 0-9]\d( [ 0-9]\d){4} ', line):
                    continue
                parts = line[:26].split()
            year, month, day, hour, minute = map(int, parts[:5])
            if not modern:
                year += 2000 if year < 80 else 1900
            stamp = datetime(year, month, day, hour, minute, int(float(parts[5])))
            first = first or stamp
            last = stamp
    if not first or first >= last or first.date() != last.date():
        raise ValueError('RINEX: 1 GPST day')
    if len(hen) != 3 or not all(math.isfinite(v) for v in hen):
        raise ValueError('H/E/N')
    return first, last, ant, hen


SYSTEM_BITS = {'G': 1, 'R': 4, 'E': 8, 'C': 32, 'J': 16}
ORBIT_MODES = ('auto', 'esa', 'broadcast', 'igs', 'code', 'gfz', 'local')
TROPOSPHERE = ('est-ztd', 'est-ztdgrad', 'saas', 'sbas')


def coverage(path, cancel):
    found = set()
    with path.open('rb') as f:
        header = f.readline()
        if path.suffix == '.nav' and float(header[:9]) < 3:
            return {'G'}
        for i, line in enumerate(f):
            if not i % 4096:
                check(cancel)
            if path.suffix == '.sp3' and line.startswith(b'P'):
                found.add(chr(line[1]))
            elif path.suffix == '.clk' and line.startswith(b'AS '):
                found.add(chr(line[3]))
            elif path.suffix == '.nav' and re.match(rb'^[GRECJ]\d\d ', line):
                found.add(chr(line[0]))
    return found



def satellites_used(path, systems, cancel, strict=True):
    # RTKLIB $SAT field 10 is the valid observation flag (vsat).
    used = {system: set() for system in systems}
    with path.open('rb') as stream:
        for i, line in enumerate(stream):
            if i % 8192 == 0:
                check(cancel)
            if line.startswith(b'$SAT,'):
                row = line.split(b',')
                if len(row) > 10 and row[9] == b'1':
                    sat = row[3].decode('ascii')
                    if sat[0] in used:
                        used[sat[0]].add(sat)
    missing = [k for k in systems if not used[k]]
    if missing and (strict or len(missing) == len(systems)):
        raise ValueError('RTKLIB: no valid observations / OBS, NAV, SP3, CLK: ' + ', '.join(missing))
    return {key: sorted(value) for key, value in used.items()}


def process(manager, obs, folder, local, offline, receiver, height, mask, forward,
            fetch, notify, warn, progress, frequency=0, frame='Native', iono=0,
            systems='G', orbit='auto', tropo='est-ztd'):
    if not systems or tropo not in TROPOSPHERE or len(set(systems)) != len(systems) or set(systems)-SYSTEM_BITS.keys():
        raise ValueError('GNSS / troposphere')
    selected = systems
    broadcast = orbit == 'broadcast'
    if broadcast:
        offline = True
        frame = 'Native'
    cancel = manager.cancel
    exe = manager.external('rtklib-ex')['rnx2rtkp']
    obs, folder = Path(obs), Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder, prefix='.ppp-') as tmp:
        work = Path(tmp)
        result = work / 'result'
        proc = result / 'processing'
        proc.mkdir(parents=True)
        staged = work / 'base.obs'
        with obs.open('rb') as src, staged.open('xb') as dst:
            while True:
                check(cancel)
                block = src.read(262144)
                if not block:
                    break
                dst.write(block)
        start, end, antenna, hen = session(staged, cancel)
        if height is not None:
            hen[0] = height
        notify('{} – {} GPST'.format(start, end))
        signals = select_frequency(staged, frequency, cancel, iono, systems)
        systems = ''.join(k for k in systems if signals['observations'][k])
        skipped = {k:'OBS' for k in selected if k not in systems}
        mode = signals['ionosphere']
        notify('GNSS ' + systems + ' · ' + signals['option'] + ' · ' + mode + ' · ' + tropo)
        if mode == 'ionex-tec' and not local.get('ionex'):
            raise ValueError('IONEX (.inx)')
        progress(10)
        if not local.get('nav'):
            cached_nav = (manager.profile / 'lftools-resources' / 'products' / start.strftime('%Y-%j')
                          / start.strftime('BRDC00IGS_R_%Y%j0000_01D_MN.rnx'))
            for ext in ('.nav', '.NAV', start.strftime('.%yn'), start.strftime('.%yN')):
                candidate = obs.with_suffix(ext)
                if candidate.is_file():
                    if systems != 'G' and not broadcast and (not offline or cached_nav.is_file()):
                        with candidate.open('rb') as stream:
                            if stream.readline(1024)[40:41] != b'M':
                                continue
                    local['nav'] = candidate
                    break
        products = obtain(manager, start, end, local, offline, fetch, notify, work, orbit, systems, bool(receiver and antenna))
        source = 'BRDC-experimental' if broadcast else sp3_frame(work / 'data.sp3')
        extra_nav = []
        if broadcast and 'R' in systems and local.get('nav'):
            with (work / 'data.nav').open('rb') as f:
                legacy = float(f.readline()[:9]) < 3
            if legacy:
                for ext in ('.gnav', '.GNAV', start.strftime('.%yg'), start.strftime('.%yG')):
                    candidate = Path(local['nav']).with_suffix(ext)
                    if candidate.is_file():
                        from shutil import copyfile
                        copyfile(candidate, work / 'data.gnav')
                        products['gnav'] = dict(source=candidate.name, sha256=digest(work / 'data.gnav', cancel))
                        extra_nav.append('data.gnav')
                        break
        if (work / 'next.sp3').exists() and sp3_frame(work / 'next.sp3') != source:
            raise ValueError('SP3: frame mismatch')
        for kind in ('nav',) if broadcast else ('nav', 'sp3', 'clk'):
            available = coverage(work / ('data.' + kind), cancel)
            if kind == 'nav' and extra_nav:
                available.add('R')
            for k in systems:
                if k not in available:
                    skipped[k] = kind.upper()
            systems = ''.join(k for k in systems if k in available)
        if not systems:
            raise ValueError('OBS / NAV / SP3 / CLK: ' + str(skipped))
        progress(35)
        calibrated = False
        receiver_path = work / 'data.atx'
        if receiver and antenna and not broadcast and not local.get('atx') and 'esa23_' in products['atx']['source']:
            receiver_path = work / 'receiver.atx'
        if receiver_path.exists() and receiver and antenna and re.fullmatch(r'[A-Za-z0-9 ._+/-]{1,20}', antenna):
            with receiver_path.open('rb') as stream:
                for i, line in enumerate(stream):
                    if i % 4096 == 0:
                        check(cancel)
                    if line[60:].strip() == b'TYPE / SERIAL NO' and line[:20].strip() == antenna.encode():
                        calibrated = True
                        break
        if not calibrated:
            warn()
        settings = {
            'pos1-posmode': 'ppp-static', 'pos1-frequency': signals['option'],
            'pos1-soltype': 'forward' if forward else 'combined',
            'pos1-elmask': mask, 'pos1-dynamics': 'off', 'pos1-tidecorr': 1,
            'pos1-ionoopt': mode, 'pos1-tropopt': tropo,
            'pos1-sateph': 'brdc' if broadcast else 'precise',
            'pos1-navsys': sum(SYSTEM_BITS[k] for k in systems),
            'pos1-posopt1': 'off' if broadcast else 'on',
            'pos1-posopt2': 'on' if calibrated else 'off', 'pos1-posopt3': 'on',
            'pos1-posopt4': 'on', 'pos2-armode': 'off', 'out-outhead': 'on',
            'out-outopt': 'on', 'out-solstatic': 'all', 'file-satantfile': 'data.atx',
            'ant1-antdelu': hen[0], 'ant1-antdele': hen[1], 'ant1-antdeln': hen[2]}
        if broadcast:
            del settings['file-satantfile']
        if len(systems) > 1:
            settings['out-outstat'] = 'residual'
        if calibrated:
            settings.update({'ant1-anttype': antenna, 'file-rcvantfile': receiver_path.name})
        if mode == 'brdc':
            with (work / 'data.nav').open('rb') as nav:
                header = nav.read(65536).split(b'END OF HEADER')[0]
            if not (
                    (b'GPSA' in header and b'GPSB' in header) or
                    (b'ION ALPHA' in header and b'ION BETA' in header)):
                raise ValueError('Broadcast: RINEX NAV GPSA/GPSB')
        if mode == 'ionex-tec':
            path = Path(local['ionex'])
            staged_ion = work / 'tec.inx'
            with path.open('rb') as src, staged_ion.open('xb') as dst:
                first = src.readline(256)
                if b'IONEX VERSION / TYPE' not in first or first[20:21] != b'I':
                    raise ValueError('IONEX VERSION / TYPE')
                dst.write(first)
                while True:
                    check(cancel)
                    chunk = src.read(262144)
                    if not chunk:
                        break
                    dst.write(chunk)
                    if dst.tell() > 160 * 1024**2:
                        raise ValueError('IONEX size')
            products['ionex'] = dict(source=path.name, sha256=digest(staged_ion, cancel))
            settings['file-ionofile'] = staged_ion.name
        conf = work / 'ppp.conf'
        conf.write_text(''.join('{}={}\n'.format(k, v) for k, v in settings.items()), encoding='ascii')
        log = proc / 'processing.log'
        progress(45)
        inputs = ['base.obs', 'data.nav'] + extra_nav
        if not broadcast:
            inputs.extend(['data.sp3', 'data.clk'])
        inputs.extend(p.name for p in sorted(work.glob('next.*')))
        run(exe, ['-k', 'ppp.conf', '-o', 'solution.pos', *inputs], work, log, cancel)
        pos = work / 'solution.pos'
        progress(68)
        n = 0
        headers = []
        with pos.open(encoding='ascii', errors='replace') as src:
            for line in src:
                if line.startswith('%'):
                    headers.append(line)
                    continue
                columns = line.split()
                if len(columns) >= 10 and columns[5] == '6' and all(math.isfinite(float(x)) for x in columns[2:5]):
                    n += 1
        if calibrated and not any('antenna1' in h and antenna in h for h in headers):
            raise ValueError('ANTEX: ' + antenna)
        ion_label = {'brdc':'Broadcast', 'dual-freq':'Iono-Free', 'est-stec':'Estimate TEC',
                     'ionex-tec':'IONEX TEC'}[mode]
        if not n or not all(word in ''.join(headers) for word in ('PPP Static', 'Broadcast' if broadcast else 'Precise', ion_label)):
            raise ValueError(('BRDC / NAV / GPS ' if broadcast else 'PPP Q=6 / SP3 / CLK / GPS ')
                             + signals['pair'] + ' / ' + mode)
        check(cancel)
        used = {}
        if len(systems) > 1:
            used = satellites_used(work / 'solution.pos.stat', systems, cancel, strict=False)
            notify('GNSS · ' + ' · '.join(k + ': ' + str(len(v)) for k,v in used.items()))
            skipped.update({k: 'RTKLIB' for k,v in used.items() if not v})
        systems = ''.join(k for k in systems if k not in skipped)
        names = dict(zip(SYSTEM_BITS, ('GPS', 'GLONASS', 'Galileo', 'BeiDou', 'QZSS')))
        notify('GNSS ✓ ' + ', '.join(names[k] for k in systems))
        if skipped:
            notify('GNSS – ' + ', '.join(names[k] + ' (' + why + ')' for k, why in skipped.items()))
        # Ask RTKLIB for its static solution, retaining the original epoch series.
        single = work / 'static.conf'
        single.write_text(conf.read_text(encoding='ascii').replace('out-outstat=residual','out-outstat=off').replace('out-solstatic=all',
                          'out-solstatic=single'), encoding='ascii')
        run(exe, ['-k', single.name, '-o', 'static.pos', *inputs], work, log, cancel)
        static = work / 'static.pos'
        rows = [r.split() for r in static.read_text(encoding='ascii', errors='replace').splitlines()
                if r.strip() and not r.startswith('%')]
        if len(rows) != 1 or len(rows[0]) < 10 or rows[0][5] != '6':
            raise ValueError('RTKLIB static PPP Q=6')
        native = list(map(float, rows[0][2:5]))
        if not all(math.isfinite(x) for x in native):
            raise ValueError('RTKLIB static XYZ')
        coords = coordinates(native, source, frame, 'None', start)
        notify('{} ({:.6f}) · {:.9f}°, {:.9f}°, h={:.4f} m'.format(
            coords['frame'], coords['epoch'], *coords['llh']))
        with (result / 'coordinates.csv').open('w', newline='', encoding='utf8') as f:
            table = csv.writer(f)
            table.writerow(['frame', 'epoch', 'latitude_deg', 'longitude_deg', 'h_m',
                            'X_m', 'Y_m', 'Z_m', 'velocity_model'])
            table.writerow([source, coords['observation_epoch'], *native, *coords['native_xyz'], 'None'])
            if frame != 'Native':
                table.writerow([frame, coords['epoch'], *coords['llh'], *coords['xyz'], coords['velocity_model']])
        progress(95)
        static.rename(result / static.name)
        single.rename(proc / single.name)
        info = dict(profile_version=4, requested=selected, excluded=skipped, troposphere=tropo, systems=systems, satellites_used=used,
                    method='BRDC experimental' if broadcast else 'PPP precise', coordinates=coords, signals=signals, engine='RTKLIB-EX 2.5.1', engine_sha256=digest(exe, cancel),
                    obs=obs.name, obs_sha256=digest(staged, cancel), products=products,
                    start_gpst=str(start), end_gpst=str(end), antenna=antenna, hen=hen,
                    receiver_antex_requested=receiver, receiver_antex_match=calibrated,
                    static_pos_sha256=digest(result / static.name, cancel),
                    epochs_q6=n, pos_sha256=digest(pos, cancel), solution=settings['pos1-soltype'],
                    status=('BRDC experimental; broadcast orbits and clocks; no datum transformation'
                            if broadcast else 'experimental; POS native; transformed coordinates in CSV and JSON'))
        (proc / 'report.json').write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding='utf8')
        conf.rename(proc / conf.name)
        pos.rename(result / pos.name)
        target = folder / (('BRDC_EXPERIMENTAL_' if broadcast else 'PPP_') + start.strftime('%Y%m%d_%H%M%S_') + work.name[5:])
        check(cancel)
        result.rename(target)
        return target, n
