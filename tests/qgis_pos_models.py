"""QGIS launcher arguments: profile, M001 static, PBJP series, IBGE POS."""
import gc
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
from qgis.core import QgsApplication, Qgis

QgsApplication.setPrefixPath(os.environ['QGIS_PREFIX_PATH'], True)
app = QgsApplication([], True, tmp.name)
app.initQgis()
profile = Path(QgsApplication.qgisSettingsDirPath()).resolve()
assert profile.is_relative_to(Path(tmp.name).resolve())
from lftools.lftools_provider import LFToolsProvider
import lftools

assert Path(lftools.__file__).resolve().parent == root
from unittest.mock import patch
from qgis.core import QgsProcessingContext, QgsProcessingFeedback
from math import isclose

with patch.object(QgsApplication, 'qgisSettingsDirPath', return_value=sys.argv[1]):
    provider = LFToolsProvider()
    registry = app.processingRegistry()
    assert registry.addProvider(provider)
    alg = registry.algorithmById('lftools:pos2layer')
    print(Qgis.QGIS_VERSION, alg.parameterDefinition('VERTICAL').options(), flush=True)

    import processing
    from unittest.mock import Mock
    from qgis.PyQt.QtWidgets import QComboBox
    from qgis.PyQt import sip
    processing.createAlgorithmDialog.__globals__['iface'] = Mock(mainWindow=lambda: None)
    dlg = processing.createAlgorithmDialog(alg.id())
    app.processEvents()
    boxes = dlg.findChildren(QComboBox)
    assert any(box.currentText() == '—' and box.findText('EGM96_15min') >= 0 for box in boxes)
    sip.delete(dlg)

    def run(path, **options):
        ctx = QgsProcessingContext()
        fb = QgsProcessingFeedback()
        params = dict(FILE=path, CRS='EPSG:4674', OUTPUT='memory:', TYPE=1)
        params.update(options)
        results, ok = alg.create().run(params,ctx,fb)
        assert ok, fb.textLog()
        layer = ctx.getMapLayer(results['OUTPUT'])
        point = next(layer.getFeatures())
        geom = point.geometry().constGet().clone()
        assert (geom.x(),geom.y(),geom.z()) == (point['lon'],point['lat'],point['h'])
        print(layer.featureCount(), point['lat'],point['lon'],point['h'],point['vel_interp'],
              point['h_normal'],point['h_geoid'], flush=True)
        return point,layer.featureCount()

    m, pb, ibge = sys.argv[2:]
    grid = 'hgeoHNOR2025_Imbituba'
    a,n = run(m, VERTICAL=grid, VEMOS=1, SOURCE_FRAME=1)
    assert a['vel_interp']=='bilinear' and a['epoch_out']==2000.4
    assert isclose(a['h_normal'],a['h']-a['offset_m']) and a['sigma_mod']>0
    b,n = run(pb, TYPE=0, VERTICAL='EGM96_15min', HEIGHT=1.2, SIGMA_X_BASE=.1)
    assert n>100 and isclose(b['h'],b['h_pos']-1.2) and b['sigma_x']>=.1
    assert isclose(b['h_geoid'],b['h']-b['offset_m'])
    c,n = run(pb, VERTICAL='hgeoHNOR2025_Santana')
    assert not c['h_normal'] and n==1
    d,n = run(ibge)
    assert d['gdop']>0 and d['frame_in']=='SIRGAS2000'
    e,n = run(pb, VERTICAL=grid, VEMOS=1, SOURCE_FRAME=1)
    assert e['vel_interp']=='nearest'
    registry.removeProvider(provider)
app.exitQgis()
tmp.cleanup()
