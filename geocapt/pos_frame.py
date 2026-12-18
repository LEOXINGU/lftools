"""Conservative POS frame identification: use evidence, not survey dates."""
from datetime import datetime
from hashlib import sha256
import json

from .ppp_frames import SIRGAS_SOURCES


def canonical(value):
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    known = (*SIRGAS_SOURCES, 'SIRGAS2000', 'ITRF2014', 'ITRF2020', 'BRDC-experimental')
    if value.casefold() == 'unknown':
        return None
    return next((frame for frame in known if frame.casefold() == value.casefold()), value)


def digest(path):
    with path.open('rb') as stream:
        h = sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
        return h.hexdigest()


def static_matches(path, data, checksum):
    """Old LFTools reports hash solution.pos, not static.pos."""
    if path.name.lower() != 'static.pos':
        return False
    if 'static_pos_sha256' in data:
        return data['static_pos_sha256'] == checksum
    rows = [line.split() for line in path.read_text(encoding='ascii').splitlines()
            if line.strip() and not line.lstrip().startswith('%')]
    if len(rows) != 1 or len(rows[0]) < 6 or rows[0][5] != '6':
        return False
    row = rows[0]
    stamp = datetime.fromisoformat(row[0].replace('/', '-') + ' ' + row[1])
    return (list(map(float, row[2:5])) == data['coordinates']['native_llh']
            and stamp == datetime.fromisoformat(data['start_gpst']))


def _english(en, pt):
    return en


def detect_frame(path, manual=None, ibge_frames=(), t=_english):
    """Return frame and provenance; reject contradictory/unrelated metadata."""
    if ibge_frames:
        frames = {canonical(frame) for frame in ibge_frames}
        if len(frames) != 1:
            raise ValueError(t('Multiple reference frames in IBGE POS.',
                               'O POS do IBGE contém vários referenciais.'))
        if manual:
            raise ValueError(t('The IBGE POS already specifies the frame. Remove report.json.',
                               'O POS do IBGE já informa o referencial. Remova o report.json.'))
        return frames.pop(), 'IBGE POS'

    declared = set()
    with path.open('r', encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if not line.strip():
                continue
            if not line.startswith('%'):
                break
            key, separator, value = line[1:].partition(':')
            if separator and key.strip().casefold() in ('frame', 'reference frame', 'coordinate frame'):
                frame = canonical(value)
                if frame:
                    declared.add(frame)

    candidates = [manual] if manual else [path.parent / 'processing' / 'report.json',
                                           path.with_name('report.json')]
    present = [file for file in candidates if manual or file.is_file()]
    if present:
        checksum = digest(path)
        verified = []
        for file in present:
            try:
                data = json.loads(file.read_text(encoding='utf-8-sig'))
                series_hash = data['pos_sha256']
                if not isinstance(series_hash, str) or len(series_hash) != 64:
                    raise ValueError('Invalid SHA-256')
                if path.name.lower() == 'static.pos':
                    matches = static_matches(path, data, checksum)
                else:
                    matches = series_hash == checksum
                if not matches:
                    raise ValueError('POS mismatch')
                verified.append((canonical(data['coordinates']['source']), file.name))
            except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError):
                continue
        if not verified:
            raise ValueError(t('Invalid report.json or POS mismatch.',
                               'O report.json é inválido ou não corresponde a este POS.'))
        declared.update(frame for frame, _ in verified if frame)
        origin = 'report.json'
    else:
        origin = t('POS header', 'cabeçalho do POS')
    if len(declared) > 1:
        raise ValueError(t('Conflicting source frames.',
                           'Referenciais de origem conflitantes.'))
    return (declared.pop(), origin) if declared else (None, '')


def resolve_conversion(selection, detected, sirgas_output, brazilian_models, ibge=False, t=_english):
    """Resolve user's choice and block unsupported or contradictory transformations."""
    if detected == 'SIRGAS2000' and not sirgas_output:
        raise ValueError(t('Select a SIRGAS2000 output CRS.',
                           'Selecione um SRC de saída SIRGAS2000.'))
    if selection == 'auto':
        if detected == 'SIRGAS2000':
            return None
        if detected in SIRGAS_SOURCES and not ibge:
            return detected
        raise ValueError(t('No supported source frame detected. Select it manually only if known.',
                           'Nenhum referencial de origem compatível foi detectado. Selecione manualmente apenas se souber qual foi usado.'))
    if selection is not None:
        if ibge:
            raise ValueError(t('Do not convert the IBGE POS again.',
                               'Não reconverta o POS do IBGE.'))
        if detected and detected != selection:
            raise ValueError(t('Detected frame {} differs from the selected frame {}.',
                               'O referencial detectado {} difere do selecionado {}.').format(detected, selection))
        return selection
    if detected and detected != 'SIRGAS2000' and (sirgas_output or brazilian_models):
        raise ValueError(t('{} requires conversion to SIRGAS2000.',
                           '{} requer conversão para SIRGAS2000.').format(detected))
    if ibge and brazilian_models and detected != 'SIRGAS2000':
        raise ValueError(t('Brazilian models require SIRGAS2000.',
                           'Modelos brasileiros requerem SIRGAS2000.'))
    return None
