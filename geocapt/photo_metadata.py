# -*- coding: utf-8 -*-
"""Leitura de metadados para Fotos com geotag. O Pillow é carregado pelo algoritmo."""

from datetime import datetime, timezone
from math import atan, degrees, hypot, isfinite
from numbers import Rational, Real
import re
from struct import error as StructError
# XMP input is size-limited and _XmpTree explicitly rejects all DTDs.
from xml.etree import ElementTree  # nosec B405


METADATA_ERRORS = (OSError, EOFError, SyntaxError, StructError, KeyError, IndexError,
                   TypeError, ValueError, OverflowError, ZeroDivisionError)
XMP_LIMIT = 256 * 1024
XMP_SCAN_LIMIT = 4 * 1024 * 1024
DJI = 'http://www.dji.com/drone-dji/1.0/'
PIX4D_CAMERA = 'http://pix4d.com/camera/1.0'
XMP_EXIF = 'http://ns.adobe.com/exif/1.0/'
RDF = '{http://www.w3.org/1999/02/22-rdf-syntax-ns#}'
ORIENTATION = ('FlightYawDegree', 'FlightPitchDegree', 'FlightRollDegree',
               'GimbalYawDegree', 'GimbalPitchDegree', 'GimbalRollDegree')
DECIMAL = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)')
COORDINATE = re.compile(r'([+-]?[0-9]+),[ \t]*([0-9]+(?:\.[0-9]+)?)(?:,[ \t]*([0-9]+(?:\.[0-9]+)?))?[ \t]*([NSEW])')


def exif_number(value):
    # IFDRational do Pillow implementa numbers.Rational.
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    if isinstance(value, Rational) and value.denominator <= 0:
        return None
    try:
        result = float(value)
        return result if isfinite(result) else None
    except (OverflowError, ValueError, ZeroDivisionError):
        return None


def exif_get(tags, tag, default=None):
    try:
        return tags.get(tag, default)
    except METADATA_ERRORS:
        return default


def exif_ifd(exif, tag):
    try:
        ifd = exif.get_ifd(tag)
        return ifd if isinstance(ifd, dict) else {}
    except METADATA_ERRORS:
        return {}


def text_value(value):
    if isinstance(value, bytes):
        value = value.decode('ascii', errors='replace')
    return value.strip(' \x00') if isinstance(value, str) else ''


def _dms(values, ref, negative, positive, limit):
    if ref not in (negative, positive) or any(v is None for v in values):
        return None
    degree, minute, second = values
    if not (0 <= degree <= limit and 0 <= minute < 60 and 0 <= second < 60):
        return None
    decimal = degree + minute / 60 + second / 3600
    if decimal > limit or (degree == limit and (minute or second)):
        return None
    return -decimal if ref == negative else decimal


def exif_coordinates(gps, allow_legacy_jpeg_ref=False):
    def axis(tag, negative, positive, limit):
        values = exif_get(gps, tag)
        if isinstance(values, (tuple, list)) and len(values) == 3:
            ref = text_value(exif_get(gps, tag - 1))
            # Alguns JPEGs antigos gravam um byte de preenchimento no
            # lugar do terminador NUL da refer?ncia EXIF de hemisf?rio.
            if allow_legacy_jpeg_ref and len(ref) == 2:
                ref = ref[:1]
            ref = ref.upper()
            return _dms(tuple(map(exif_number, values)), ref, negative, positive, limit)
        return None

    lat = axis(2, 'S', 'N', 90)
    lon = axis(4, 'W', 'E', 180)
    return (lon, lat) if None not in (lon, lat) else None


def exif_altitude(gps, version):
    stored_ref = exif_get(gps, 5)
    ref = 0 if stored_ref is None else stored_ref
    if isinstance(ref, bytes) and len(ref) == 1:
        ref = ref[0]
    value = exif_number(exif_get(gps, 6))
    if type(ref) is not int or ref not in (0, 1, 2, 3) or value is None or value < 0:
        return None, None
    # CIPA DC-008: Exif 3.x distingue alturas elipsoidais (0/1)
    # das referidas ao nível do mar (2/3), ao contrário de Exif 2.x.
    version = text_value(version)
    vertical = 'UNKNOWN'
    if ref in (2, 3):
        vertical = 'SEA_LEVEL'
    elif stored_ref is not None and re.fullmatch(r'[0-9]{4}', version):
        vertical = 'ELLIPSOID' if int(version) >= 300 else 'SEA_LEVEL'
    return (-value if ref in (1, 3) else value), vertical


def photo_date(tag):
    for date_tag, fractions_tag, offset_tag in ((36867, 37521, 36881), (306, 37520, 36880)):
        value = text_value(tag(date_tag))
        if not value:
            continue
        try:
            stamp = datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
        except ValueError:
            continue
        fractions = text_value(tag(fractions_tag))
        if re.fullmatch(r'[0-9]{1,32}', fractions):
            stamp = stamp.replace(microsecond=int(fractions[:6].ljust(6, '0')))
        offset = text_value(tag(offset_tag))
        if re.fullmatch(r'[+-](?:0[0-9]|1[0-4]):[0-5][0-9]', offset):
            with_offset = datetime.fromisoformat(stamp.isoformat() + offset)
            try:
                utc_order(with_offset)
                stamp = with_offset
            except OverflowError:
                pass
        return stamp
    return None


def positive(value):
    return value if value is not None and value > 0 else None


def integer(value):
    if value is not None and -2147483648 <= value <= 2147483647 and int(value) == value:
        return int(value)
    return None


def camera_values(img, exif, tag, raw):
    focal = positive(exif_number(tag(37386)))
    equiv = positive(exif_number(tag(41989)))
    exif_size = tuple(positive(integer(exif_number(tag(key)))) for key in (40962, 40963))
    width, height = exif_size
    if raw or img.format == 'TIFF':
        # Só confia no IFD exibido se ele não for uma miniatura. DNG com
        # RAW em SubIFD e preview no IFD0 pode ficar sem dimensões.
        subfile = integer(exif_number(exif_get(exif, 254, 0)))
        photo = exif_get(exif, 262)
        main = subfile == 0 and (not raw or photo in (32803, 34892))
        width, height = img.size if main else (None, None)
    elif img.format in ('JPEG', 'MPO'):
        width, height = img.size
    unit = integer(exif_number(tag(41488)))
    # EXIF: polegada, centímetro, milímetro e micrômetro.
    scale = {2: 25.4, 3: 10.0, 4: 1.0, 5: 0.001}.get(unit)
    sensor_w = sensor_h = fov_h = fov_v = fov_d = None
    if scale is not None and (width, height) == exif_size and width and height:
        xr, yr = (positive(exif_number(tag(key))) for key in (41486, 41487))
        if xr and yr:
            w, h = width * scale / xr, height * scale / yr
            if isfinite(w) and isfinite(h) and w > 0 and h > 0:
                sensor_w, sensor_h = w, h
                if focal:
                    fov_h, fov_v, fov_d = (
                        degrees(2 * atan((dimension / focal) / 2))
                        for dimension in (w, h, hypot(w, h))
                    )
    return (focal, equiv, sensor_w, sensor_h, width, height, fov_h, fov_v, fov_d)


def exposure_values(tag):
    def apex(direct, alternate, multiplier):
        value = positive(exif_number(tag(direct)))
        if value is not None:
            return value
        value = exif_number(tag(alternate))
        if value is not None:
            try:
                result = 2 ** (value * multiplier)
                if isfinite(result) and result > 0:
                    return result
            except OverflowError:
                pass
        return None

    iso = tag(34855)
    if isinstance(iso, (tuple, list)):
        iso = iso[0] if len(iso) == 1 else None
    iso = positive(integer(exif_number(iso)))
    if iso in (None, 65535):
        iso = positive(integer(exif_number(tag(34867))))
    return (iso, apex(33437, 37378, 0.5), apex(33434, 37377, -1),
            exif_number(tag(37380)))


class _XmpTree(ElementTree.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError('XMP DTD')


def _embedded_xmp(filepath):
    # Busca complementar limitada para arquivos que não expõem o pacote via Pillow.
    opening = re.compile(rb'<((?:[A-Za-z_][\w.-]{0,31}:)?xmpmeta)(?=[\s>])')
    with open(filepath, 'rb') as stream:
        window = b''
        for _ in range(XMP_SCAN_LIMIT // 65536):
            chunk = stream.read(65536)
            if not chunk:
                break
            window += chunk
            match = opening.search(window)
            if match:
                closing = b'</' + match[1] + b'>'
                remaining = XMP_LIMIT - (len(window) - match.start())
                if remaining > 0:
                    window += stream.read(remaining)
                end = window.find(closing, match.end())
                if end >= 0 and end + len(closing) - match.start() <= XMP_LIMIT:
                    return window[match.start():end + len(closing)]
                return None
            window = window[-64:]
    return None


def extract_xmp_metadata(img, filepath):
    # Pacote bruto exposto pelo Pillow para APP1 JPEG e tag 700 TIFF/DNG.
    # O parser abaixo aplica limites antes de processar XML.
    raw = img.info.get('xmp')
    if raw is None and img.format in ('JPEG', 'MPO'):
        raw = next((data[29:] for marker, data in img.applist
                    if marker == 'APP1' and data.startswith(b'http://ns.adobe.com/xap/1.0/\x00')), None)
    if raw is None and img.format == 'TIFF':
        raw = exif_get(img.tag_v2, 700)
    try:
        if raw is None:
            raw = _embedded_xmp(filepath)
        if not isinstance(raw, bytes) or not 0 < len(raw) <= XMP_LIMIT:
            return {}
        root = ElementTree.fromstring(raw.rstrip(b'\x00'), parser=ElementTree.XMLParser(target=_XmpTree()))  # nosec B314
    except (OSError, ElementTree.ParseError, ValueError, LookupError):
        return {}

    # Lê propriedades do assunto principal do RDF, descartando conflitos.
    result = {}
    conflicts = set()
    dji_prefix = '{' + DJI + '}'
    pix4d_legacy = '{' + PIX4D_CAMERA + '/}'
    prefixes = (dji_prefix, '{' + XMP_EXIF + '}', '{' + PIX4D_CAMERA + '}', pix4d_legacy)
    for rdf in root.iter(RDF + 'RDF'):
        for desc in rdf.findall(RDF + 'Description'):
            subject = desc.get(RDF + 'about', '')
            if subject not in ('', 'DJI Meta Data'):
                continue
            for name, value in (*desc.attrib.items(), *((e.tag, e.text) for e in desc if not len(e))):
                allowed = (dji_prefix,) if subject else prefixes
                if name.startswith(allowed) and value and len(value) <= 128:
                    if name.startswith(pix4d_legacy):
                        name = '{' + PIX4D_CAMERA + '}' + name[len(pix4d_legacy):]
                    value = value.strip()
                    if name in result and result[name] != value:
                        conflicts.add(name)
                    result[name] = value
    return {name: value for name, value in result.items() if name not in conflicts}


def xmp_text(xmp, name, namespace=DJI):
    return xmp.get('{' + namespace + '}' + name, '')


def xmp_number(value):
    if DECIMAL.fullmatch(value):
        result = float(value)
        return result if isfinite(result) else None
    return None


def pix4d_camera_orientation(xmp):
    angles = []
    for axis in ('Yaw', 'Pitch', 'Roll'):
        raw = xmp_text(xmp, axis, PIX4D_CAMERA)
        value = xmp_number(raw)
        if value is None and re.fullmatch(r'[+-]?[0-9]+/[0-9]+', raw):
            numerator, denominator = map(int, raw.split('/'))
            if denominator:
                value = numerator / denominator
        angles.append(value)
    return tuple(angles)


def xmp_coordinates(xmp):
    def axis(value, negative, positive, limit):
        decimal = xmp_number(value)
        if decimal is not None:
            return decimal if abs(decimal) <= limit else None
        match = COORDINATE.fullmatch(value)
        if not match:
            return None
        degree, minute, second, ref = match.groups()
        if second is not None and '.' in minute:
            return None
        if (degree.startswith('-') and ref != negative) or (degree.startswith('+') and ref != positive):
            return None
        return _dms((abs(float(degree)), float(minute), float(second or 0)), ref, negative, positive, limit)

    for namespace, names in ((DJI, ('GpsLatitude', 'GpsLongitude')),
                             (DJI, ('GPSLatitude', 'GPSLongitude')),
                             (XMP_EXIF, ('GPSLatitude', 'GPSLongitude'))):
        if namespace == DJI and xmp_text(xmp, 'GpsStatus').lower() in ('invalid', 'none', 'no', '0'):
            continue
        lat = axis(xmp_text(xmp, names[0], namespace), 'S', 'N', 90)
        lon = axis(xmp_text(xmp, names[1], namespace), 'W', 'E', 180)
        if None not in (lon, lat):
            return lon, lat
    return None


def utc_order(stamp):
    return stamp.astimezone(timezone.utc).replace(tzinfo=None) if stamp.tzinfo else stamp
