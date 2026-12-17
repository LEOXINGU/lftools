"""QGIS Python launcher arguments: staging folder and RTKLIB source ZIP."""
import os
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent))
sys.path.append(str(Path(os.environ['QGIS_PREFIX_PATH']) / 'python' / 'plugins'))
tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ['QGIS_CUSTOM_CONFIG_PATH'] = tmp.name
os.environ['QT_QPA_PLATFORM'] = 'minimal'
from qgis.core import (QgsApplication, Qgis, QgsProcessingContext,
                       QgsProcessingFeedback)

QgsApplication.setPrefixPath(os.environ['QGIS_PREFIX_PATH'], True)
app = QgsApplication([], False, tmp.name)
app.initQgis()
profile = Path(QgsApplication.qgisSettingsDirPath()).resolve()
assert profile.is_relative_to(Path(tmp.name).resolve())
from lftools.lftools_provider import LFToolsProvider
from lftools.geocapt.resource_manager import ResourceManager
import lftools

assert Path(lftools.__file__).resolve().parent == root
provider = LFToolsProvider()
registry = app.processingRegistry()
assert registry.addProvider(provider)
try:
    import gzip
    import json
    import subprocess
    import zipfile
    from unittest.mock import patch
    from lftools.processing_provider.Gnss_RinexConverter import RinexConverter
    from qgis.PyQt.QtGui import QImage
    alg = registry.algorithmById('lftools:rinexconverter')
    print(Qgis.QGIS_VERSION, len(provider.algorithms()), alg.displayName(), flush=True)
    for lang, expected in [('en', 'RINEX converter'), ('pt', 'Conversor RINEX'), ('es', 'Conversor RINEX')]:
        with patch.object(RinexConverter, 'LOC', lang):
            sample = alg.create()
            assert sample.displayName() == expected and sample.groupId() == 'gnss'
            assert len([p for p in sample.parameterDefinitions()
                        if not p.flags() & Qgis.ProcessingParameterFlag.Advanced]) == 4
            assert not QImage(str(root / sample.figure)).isNull()
            assert not sample.icon().isNull()
            help_text = sample.shortHelpString()
            assert help_text.count('Hatanaka') == 1
            assert {'pt': 'pelo método', 'en': 'supported RINEX versions',
                    'es': 'con el método'}[lang] in help_text
            assert sample.tags().count('Hatanaka') == 1
            for param in sample.parameterDefinitions():
                assert 'hatanaka' not in param.description().lower()
                if hasattr(param, 'options'):
                    assert all('hatanaka' not in option.lower() for option in param.options())
            if lang == 'es':
                assert 'Versión' in sample.parameterDefinition('VERSION').description()
            del sample
    mgr = ResourceManager(profile)
    for engine in ('rtklib-ex', 'rnxcmp'):
        entry = mgr.engine_entry(engine)
        package = Path(sys.argv[1]) / entry['release'] / entry['files'][0]['name']
        assert mgr.install_engine(engine, archive=package)[0] == 'installed'
    home = Path(tmp.name) / 'Estação GNSS'
    home.mkdir()
    with zipfile.ZipFile(sys.argv[2]) as z:
        for name in ['07590920.05o', '07590920.05n', 'ubx_20080526.ubx',
                     'testglo.rtcm2', 'testglo.rtcm3', 'javad_20110115.jps']:
            (home / name).write_bytes(z.read(next(n for n in z.namelist() if n.endswith('/'+name))))

    def run(name, **kwargs):
        params = dict(INPUT=str(home / name), FOLDER=str(home / 'Saída com espaços'), **kwargs)
        feedback = QgsProcessingFeedback()
        result, ok = alg.run(params, QgsProcessingContext(), feedback)
        assert ok, feedback.textLog()
        info = json.loads(Path(result['REPORT']).read_text(encoding='utf8'))
        assert Path(result['LOG']).is_file()
        print(name, [(k, v['records']) for k,v in info['files'].items()], flush=True)
        return result, info

    obs = (home / '07590920.05o').read_bytes()
    out, info = run('07590920.05o', VERSION=1)
    v3 = Path(out['OBS']).read_bytes()
    assert b'TRIMBLE 5700' in v3 and v3.startswith(b'     3.05')
    for data, name in [(obs,'Base São João.05D'), (v3,'RINEX.crx.gz')]:
        compressed = subprocess.run([str(mgr.external('rnxcmp')['rnx2crx'])],
                                    input=data, capture_output=True, check=True, timeout=30).stdout
        payload = gzip.compress(compressed) if name.endswith('.gz') else compressed
        (home / name).write_bytes(payload)
        out, info = run(name)
        assert (home / name).read_bytes() == payload
        assert Path(out['OBS']).suffix == '.obs'
        assert json.loads(out['FILES']) == [out['OBS']]
        assert list(info['files']) == [Path(out['OBS']).name]
        assert set(info['engines']) == {'crx2rnx'}
        clean = lambda b: [s.rstrip() for s in b.splitlines()]
        assert clean(Path(out['OBS']).read_bytes()) == clean(data)
        assert next(iter(info['files'].values()))['records'] == 120
    with zipfile.ZipFile(home / 'estação.zip', 'w') as z:
        z.writestr('data/estação.crx.gz', payload)
    out, info = run('estação.zip', VERSION=6, INTERVAL=60, TOLERANCE=0.01, MARKER='BASE', HEN='1.52/0/0')
    assert next(iter(info['files'].values()))['records'] == 60
    assert b'BASE ' in Path(out['OBS']).read_bytes()
    nav, _ = run('07590920.05n')
    assert 'OBS' not in nav
    raw, _ = run('ubx_20080526.ubx')
    assert 'OBS' in raw and 'NAV' in raw
    from qgis.PyQt.QtCore import QDateTime
    from lftools.geocapt.rtcm import detect
    assert detect(home / 'testglo.rtcm2') == 'rtcm2'
    reference = QDateTime.fromString('2009-04-01 00:00:56', 'yyyy-MM-dd HH:mm:ss')
    sample = 'Base-2009-04-01-00_00_01-M001.rtcm'
    (home / sample).write_bytes((home / 'testglo.rtcm3').read_bytes())
    _, info = run(sample)
    assert info['reference_source'] == 'filename' and info['settings']['reference'].endswith('00:00:01')
    _, info = run(sample, REFERENCE=reference)
    assert info['reference_source'] == 'manual' and info['settings']['reference'].endswith('00:00:56')
    assert not alg.parameterDefinition('USE_MTIME').defaultValue()
    raw = (home / 'testglo.rtcm3').read_bytes()
    for kind, frame in [('1013', 'd300093f5000d68a0000003c5efadb'),
                        ('1029', 'd30009405000d68a00000000bcafba')]:
        (home / 'internal.rtcm').write_bytes(bytes.fromhex(frame) + raw)
        _, info = run('internal.rtcm', USE_MTIME=True)
        assert info['reference_source'] == 'rtcm' + kind
        assert info['settings']['reference'] == '2009-04-01 00:00:15'
    import calendar
    stamp = calendar.timegm((2009, 4, 1, 0, 0, 0))
    archive = home / 'unknown.rtcm.gz'
    archive.write_bytes(gzip.compress(raw))
    os.utime(archive, (stamp, stamp))
    _, info = run(archive.name, USE_MTIME=True)
    assert info['reference_source'] == 'mtime'
    assert info['settings']['reference'] == '2009-04-01 00:00:15'
    run('javad_20110115.jps', VERSION=6)
finally:
    registry.removeProvider(provider)
    app.exitQgis()
    tmp.cleanup()
