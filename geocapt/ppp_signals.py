"""Select GNSS bands and ionospheric correction in RTKLIB-EX 2.5.1."""
import math
from .rinex_io import check


def _epochs(src, modern, count):
    for line in src:
        if modern:
            if not line.startswith(b'>'):
                continue
            flag, ns = int(line[31:32]), int(line[32:35])
            rows = [src.readline() for _ in range(ns)]
            if flag in (0, 1):
                yield [(chr(r[0]), r[3:]) for r in rows if r]
        else:
            if not line.strip():
                continue
            flag, ns = int(line[28:29]), int(line[29:32])
            if flag not in (0, 1, 6):
                for _ in range(ns):
                    src.readline()
                continue
            ids = line[32:68].rstrip(b'\r\n')
            for _ in range((ns-1)//12):
                ids += src.readline()[32:68].rstrip(b'\r\n')
            rows = []
            for i in range(ns):
                data = b''.join(src.readline().rstrip(b'\r\n').ljust(80)[:80]
                                for _ in range((count+4)//5))
                rows.append((ids[i*3:i*3+1].decode('ascii').strip() or 'G', data))
            if flag in (0, 1):
                yield rows


# Preserve existing Processing frequency indices 0, 1 and 2.
FREQUENCIES = ('auto', 'l1+l2', 'l1+l2+l5', 'l1', 'l1+l2+l5+l6')
IONOSPHERE = ('auto', 'brdc', 'dual-freq', 'est-stec', 'ionex-tec')


# RTKLIB code2freq_* slot order. GLONASS uses G1/G2 in both IF modes.
BANDS = {'G': '125', 'R': '122', 'E': '175', 'C': '275', 'J': '125'}


def select_frequency(obs, choice, cancel, iono=0, systems='G'):
    with obs.open('rb') as src:
        modern = float(src.readline()[:9]) >= 3
        codes = {k: [] for k in systems}
        common, system = [], ''
        for line in src:
            label = line[60:].strip()
            if label == b'END OF HEADER':
                break
            if modern and label == b'SYS / # / OBS TYPES':
                if line[:1] != b' ':
                    system = chr(line[0])
                if system in codes:
                    codes[system].extend(line[7:60].decode('ascii').split())
            if not modern and label == b'# / TYPES OF OBSERV':
                common.extend(line[6:60].decode('ascii').split())
        slots = {}
        for k in systems:
            names = codes[k] if modern else common
            slots[k] = {slot: [(i,j) for i,c in enumerate(names) for j,l in enumerate(names)
                                if c[:2] in ('C'+b,'P'+b) and l == 'L'+c[1:]]
                        for slot,b in zip('125', BANDS[k])}
        totals = {b: dict.fromkeys(systems, 0) for b in '125'}
        scores = {b: [0, 0] for b in totals}
        for index, rows in enumerate(_epochs(src, modern, len(common))):
            if index % 256 == 0:
                check(cancel)
            counts = dict.fromkeys('125', 0)
            for k, row in rows:
                if k not in slots:
                    continue
                def valid(i):
                    field = row[16*i:16*i+14].strip()
                    return bool(field) and math.isfinite(float(field)) and float(field) != 0
                def pair(b):
                    return any(valid(i) and valid(j) for i,j in slots[k][b])
                if pair('1'):
                    for b in counts:
                        if b == '1' or pair(b):
                            counts[b] += 1
                            totals[b][k] += 1
            for b, n in counts.items():
                scores[b][0] += int(n >= 4)
                scores[b][1] += n
    automatic = choice == 0
    mode = IONOSPHERE[iono]
    if choice == 0:
        band = max('25', key=scores.get)
        if not scores[band][0]:
            band = '1'
        choice = {'1': 3, '2': 1, '5': 2}[band]
    else:
        band = ('', '2', '5', '1', '5')[choice]
    if mode == 'auto':
        mode = 'brdc' if band == '1' else 'dual-freq'
    if band == '1' and mode in ('dual-freq', 'est-stec'):
        raise ValueError('GNSS L1: Broadcast / IONEX')
    if mode == 'est-stec' and not scores['2'][0]:
        raise ValueError('Estimate STEC: GNSS L1 + L2')
    if not scores[band][0]:
        raise ValueError('GNSS L' + band + ': < 4 satellites')
    label = 'L1' if band == '1' else 'L1/L' + band
    if mode != 'dual-freq' and band == '5':
        label = 'L1+L2+L5'
    return dict(observations=totals[band], automatic=automatic, pair=label, scores=scores,
                option=FREQUENCIES[choice], ionosphere=mode)
