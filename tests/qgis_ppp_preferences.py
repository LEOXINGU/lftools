"""Run with a QGIS Python launcher to test PPP settings and GUI defaults."""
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
provider = LFToolsProvider()
registry = app.processingRegistry()
assert registry.addProvider(provider)
from qgis.core import QgsProcessingContext, QgsSettings
from qgis.PyQt import sip
from qgis.PyQt.QtWidgets import QComboBox
from unittest.mock import Mock
import processing
processing.createAlgorithmDialog.__globals__['iface'] = Mock(mainWindow=lambda: None)
alg = registry.algorithmById('lftools:ppp')
ctx = QgsProcessingContext()
testfile = str(Path(__file__).resolve())
assert alg.parameterDefinition('VELOCITY') is None
assert alg.parameterDefinition('SYSTEMS').defaultValue() == list(range(5))
assert len([p for p in alg.parameterDefinitions() if not p.flags() & Qgis.ProcessingParameterFlag.Advanced]) == 5
opts = dict(TROPO=2, SYSTEMS=[0, 1], ORBIT=1, FRAME=1, FILTER=1, OFFLINE=True, RECEIVER=False,
            MASK=12.5, FREQUENCY=3, IONO=4, IONEX=testfile, ATX=testfile,
            SP3=testfile, CLK=testfile)
alg.save_preferences(opts, ctx)
clone = alg.create()
for name, value in opts.items():
    result = clone.parameterDefinition(name).defaultValueForGui()
    assert result == value, (name, result, value)
assert clone.parameterDefinition('MASK').defaultValue() == 10
dlg = processing.createAlgorithmDialog(alg.id())
app.processEvents()
labels = [box.currentText() for box in dlg.findChildren(QComboBox)]
print(Qgis.QGIS_VERSION, labels, flush=True)
assert {'Forward', 'SIRGAS2000', 'Saastamoinen', 'L1', 'IONEX TEC'} <= set(labels)
sip.delete(dlg)
alg.save_preferences(dict(SP3='', CLK='', MASK=0, OFFLINE=False), ctx)
assert not QgsSettings().contains('lftools/ppp/SP3')
clone = alg.create()
assert clone.parameterDefinition('MASK').defaultValueForGui() == 0
assert not clone.parameterDefinition('OFFLINE').defaultValueForGui()
del clone, dlg, alg, ctx
gc.collect()
registry.removeProvider(provider)
app.exitQgis()
tmp.cleanup()
