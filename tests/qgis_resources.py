"""Run with a QGIS Python launcher and an offline model directory. --online is opt-in."""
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
    alg = registry.algorithmById('lftools:resources')
    print(Qgis.QGIS_VERSION, len(provider.algorithms()), alg.displayName(), flush=True)
    assert not (profile / 'lftools-resources').exists()
    from qgis.PyQt.QtGui import QImage
    from lftools.processing_provider.Gnss_Resources import Resources
    from unittest.mock import patch
    for lang, display, settings in (
        ('en', 'Download and install resources', 'Advanced options'),
        ('pt', 'Download e instalação de recursos', 'Opções avançadas'),
        ('es', 'Descarga e instalación de recursos', 'Opciones avanzadas'),
    ):
        with patch.object(Resources, 'LOC', lang):
            sample = alg.create()
            help_text = sample.shortHelpString()
            assert sample.displayName() == display
            assert settings in help_text and help_text.count('Hatanaka') == 1
            assert not sample.icon().isNull() and 'Hatanaka' in sample.tags()
            assert not QImage(str(root / sample.figure)).isNull()
            assert sample.figure in help_text and 'https://geoone.com.br/pvgnss/' in help_text
            assert all('Hatanaka' not in p.description() for p in sample.parameterDefinitions())
            if lang == 'es':
                assert 'incertidumbre' in sample.parameterDefinition('HGEOHNOR2025_SANTANA').description()
                assert 'descargados' in sample.parameterDefinition('OFFLINE').description()
            print(lang, display, flush=True)
            del sample
    assert not any(p.name().startswith('WMM') for p in alg.parameterDefinitions())
    assert '/releases/download/' not in alg.shortHelpString()
    for url in Resources.PROJECTS.values():
        assert url in alg.shortHelpString()
    defaults = {p.name() for p in alg.parameterDefinitions() if p.defaultValue()}
    assert defaults == {'INSTALL_ENGINES', 'HGEOHNOR2025_IMBITUBA', 'HGEOHNOR2025_SANTANA',
                        'EGM96_15MIN'}, defaults
    assert 'RTKLIB-EX 2.5.1' in alg.shortHelpString()
    params = {p.name(): False for p in alg.parameterDefinitions() if p.name() not in ('OFFLINE', 'RTKLIB_ZIP')}
    params.update(EGM96_15MIN=True, OFFLINE=str(Path(sys.argv[1]).resolve()))
    mgr = ResourceManager(profile)
    for field in ('OFFLINE', 'RTKLIB_ZIP'):
        param = alg.parameterDefinition(field)
        if param:
            assert param.flags() & Qgis.ProcessingParameterFlag.Advanced
    if '--engines' in sys.argv:
        engine_params = dict(params, INSTALL_ENGINES=True, EGM96_15MIN=False)
        for step in ('install', 'cache'):
            fb = QgsProcessingFeedback()
            result, ok = alg.run(engine_params, QgsProcessingContext(), fb)
            assert ok, fb.textLog()
            assert not (profile / 'lftools-resources' / 'models').exists()
            for engine, title in alg.ENGINES:
                if mgr.engine_entry(engine):
                    assert len(ResourceManager(profile).external(engine)) == 2
                    assert title in result['SUMMARY']
            print(step, result, flush=True)
    if '--manual' in sys.argv:
        archive = sys.argv[sys.argv.index('--manual') + 1]
        before = mgr.engine_folder('rtklib-ex')
        fb = QgsProcessingFeedback()
        from unittest.mock import patch
        with patch('lftools.processing_provider.Gnss_Resources.download',
                   side_effect=AssertionError('Unexpected download in manual mode')):
            result, ok = alg.run(dict(params, RTKLIB_ZIP=archive, EGM96_15MIN=False),
                                 QgsProcessingContext(), fb)
        assert ok, fb.textLog()
        assert len(mgr.manual_rtklib()) == 2
        assert mgr.engine_folder('rtklib-ex') == before
        print('manual', result, flush=True)
    for mode in ['offline', 'cache'] + (['online'] if '--online' in sys.argv else []):
        if mode == 'online':
            params.pop('OFFLINE')
            params['FORCE'] = True
        previous = mgr.locate('egm96_15min')
        feedback = QgsProcessingFeedback()
        result, ok = alg.run(params, QgsProcessingContext(), feedback)
        assert ok, feedback.textLog()
        current = mgr.locate('egm96_15min')
        assert list(mgr.installed_models()) == ['egm96_15min']
        assert current and (current == previous) == (mode == 'cache')
        print(mode, result, flush=True)
finally:
    registry.removeProvider(provider)
    app.exitQgis()
    tmp.cleanup()
