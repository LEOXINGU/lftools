"""QGIS Python launcher arguments: engine folder, OBS, output folder, optional SP3 CLK ATX."""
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
import json
try:
    alg = registry.algorithmById('lftools:ppp')
    assert alg
    mgr = ResourceManager(profile)
    mgr.configure_engine('rtklib-ex', Path(sys.argv[1]))
    opts = dict(OBS=sys.argv[2], FOLDER=sys.argv[3])
    if len(sys.argv) >= 7:
        opts.update(SP3=sys.argv[4], CLK=sys.argv[5], ATX=sys.argv[6], OFFLINE=True)
    for mode in (0, 1):
        fb = QgsProcessingFeedback()
        opts['FILTER'] = mode
        out, ok = alg.run(opts, QgsProcessingContext(), fb)
        print(Qgis.QGIS_VERSION, fb.textLog()[-800:], flush=True)
        assert ok
        info = json.loads(Path(out['REPORT']).read_bytes())
        assert info['epochs_q6'] and info['solution'] == ('combined', 'forward')[mode]
        assert all(Path(v).exists() for v in out.values())
        opts['OFFLINE'] = True
finally:
    registry.removeProvider(provider)
    app.exitQgis()
    tmp.cleanup()
