"""Run with a QGIS Python launcher to test all three Processing dialogs."""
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
from qgis.PyQt.QtWidgets import QDateTimeEdit
from qgis.PyQt.QtCore import QDateTime
from qgis.core import QgsProcessingModelAlgorithm
from processing.gui.BatchAlgorithmDialog import BatchAlgorithmDialog
from processing.modeler.ModelerParametersDialog import ModelerParametersDialog
from unittest.mock import Mock
import processing
processing.createAlgorithmDialog.__globals__['iface'] = Mock(mainWindow=lambda: None)
alg = registry.algorithmById('lftools:rinexconverter')
model = QgsProcessingModelAlgorithm()
for factory in (lambda: processing.createAlgorithmDialog(alg.id()),
                lambda: BatchAlgorithmDialog(alg.create()),
                lambda: ModelerParametersDialog(alg.create(), model)):
    dlg = factory()
    app.processEvents()
    edits = dlg.findChildren(QDateTimeEdit)
    print(Qgis.QGIS_VERSION, type(dlg).__name__, len(edits), flush=True)
    assert len(edits) >= 3
    for edit in edits:
        assert edit.displayFormat() == 'dd/MM/yyyy HH:mm:ss', edit.displayFormat()
        edit.setDateTime(QDateTime.fromString('2026-12-01 12:34:56', 'yyyy-MM-dd HH:mm:ss'))
        assert edit.dateTime().time().second() == 56
        assert edit.text().endswith('12:34:56'), edit.text()
    from qgis.PyQt import sip
    sip.delete(dlg)
    del dlg
del edits, edit, model, alg, factory
gc.collect()
registry.removeProvider(provider)
app.exitQgis()
tmp.cleanup()
