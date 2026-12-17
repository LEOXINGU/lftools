"""Bounded RTCM framing checks before calling convbin."""
import re
from datetime import datetime, timedelta, timezone


def _frames(data, pattern):
    for match in re.finditer(pattern, data):
        i = match.start()
        size = int.from_bytes(data[i+1:i+3], 'big')
        end = i + 3 + size
        if size < 2 or end + 3 > len(data):
            continue
        crc = 0
        for byte in data[i:end]:
            crc ^= byte << 16
            for _ in range(8):
                crc = (crc << 1) ^ (0x1864CFB if crc & 0x800000 else 0)
        if crc == int.from_bytes(data[end:end+3], 'big'):
            yield data[i+3:end]


def _v3(data):
    return next(_frames(data, rb'\xd3[\x00-\x03]'), None) is not None


def _v2(data):
    # RTCM SC-104 uses GPS navigation word parity and inverted data after D30*=1.
    masks = (0xBB1F3480, 0x5D8F9A40, 0xAEC7CD00, 0x5763E680, 0x6BB1F340, 0x8B7A89C0)
    for block in re.finditer(rb'[\x40-\x7f]{10,}', data):
        bits = '00' + ''.join(format(b & 63, '06b')[::-1] for b in block.group())
        for match in re.compile('(?=01100110|10011001)').finditer(bits, 2):
            pos = match.start() - 2
            count = 2
            for n in range(33):
                offset = pos + 30*n
                if offset + 32 > len(bits):
                    break
                word = int(bits[offset:offset+32], 2)
                if word & 0x40000000:
                    word ^= 0x3FFFFFC0
                if n == 0 and (word >> 22) & 255 != 0x66:
                    break
                parity = 0
                for mask in masks:
                    parity = 2*parity + (bin(word & mask).count('1') % 2)
                if parity != word & 63:
                    break
                if n == 1:
                    count += (word >> 9) & 31
                if n + 1 == count:
                    return True
    return False


def detect(path):
    with path.open('rb') as stream:
        data = stream.read(65536)
    v2, v3 = _v2(data), _v3(data)
    if v2 == v3:
        raise ValueError('Format: ' + path.name)
    return 'rtcm2' if v2 else 'rtcm3'


def polaris_time(name):
    match = re.match(r'^(?:Base|Rover)-(\d{4}-\d\d-\d\d-\d\d_\d\d_\d\d)(?=-|\.|$)', name, re.I)
    if match:
        try:
            return datetime.strptime(match[1], '%Y-%m-%d-%H_%M_%S').strftime('%Y-%m-%d %H:%M:%S')
        except ValueError:
            pass


# GPS-UTC transitions from RTKLIB 2.5.1 rtkcmn.c, effective at midnight UTC.
_LEAPS = [datetime(y, m, 1) for y, m in (
    (1981, 7), (1982, 7), (1983, 7), (1985, 7), (1988, 1), (1990, 1),
    (1991, 1), (1992, 7), (1993, 7), (1994, 7), (1996, 1), (1997, 7),
    (1999, 1), (2006, 1), (2009, 1), (2012, 7), (2015, 7), (2017, 1))]


def _gps(utc):
    return (utc + timedelta(seconds=sum(utc >= t for t in _LEAPS))).strftime('%Y-%m-%d %H:%M:%S')


def _internal(path, cancel):
    # Only inspect CRC-verified 1013 and 1029 frames. Preserve split frames.
    from .rinex_io import check
    pattern = rb'\xd3[\x00-\x03][\s\S](?:\x3f[\x50-\x5f]|\x40[\x50-\x5f])'
    with path.open('rb') as stream:
        tail = b''
        while True:
            check(cancel)
            chunk = stream.read(262144)
            if not chunk:
                return None
            data = tail + chunk
            for payload in _frames(data, pattern):
                if len(payload) < 9:
                    continue
                kind = int.from_bytes(payload[:2], 'big') >> 4
                day = int.from_bytes(payload[3:5], 'big')
                seconds = int.from_bytes(payload[5:8], 'big') >> 7
                if day < 44244 or seconds >= 86400:
                    continue
                if kind == 1013:
                    count = (payload[7] >> 2) & 31
                    if len(payload)*8 < 70 + 29*count:
                        continue
                elif len(payload) != 9 + payload[8] or payload[7] & 127 > payload[8]:
                    continue
                utc = datetime(1858, 11, 17) + timedelta(days=day, seconds=seconds)
                return _gps(utc), 'rtcm' + str(kind)
            tail = data[-1028:]


def reference(fmt, settings, name, path, source, cancel):
    if settings.get('reference'):
        return settings['reference'], 'manual'
    if fmt == 'rtcm3':
        named = polaris_time(name)
        if named:
            return named, 'filename'
        stamp = _internal(path, cancel)
        if stamp:
            return stamp
    # RTCM 2 type 14 only stores a modulo-1024 week.
    if settings.get('use_mtime'):
        utc = datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).replace(tzinfo=None)
        if utc >= datetime(1980, 1, 6):
            return _gps(utc), 'mtime'
    raise ValueError('RTCM: GPST (YYYY-MM-DD HH:MM:SS)')
