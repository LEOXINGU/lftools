"""QGIS launcher arguments: extracted lftools directory, installed reference profile."""
import gc
import os
import sys
import tempfile
from pathlib import Path

root = Path(sys.argv[1]).resolve()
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

from datetime import date
from lftools import geomag, expressions
from lftools.geocapt.resource_manager import ResourceManager
from lftools.geocapt.network import download
from lftools.geocapt.adjust import AjustVertical
from lftools.processing_provider.Rast_bandArithmetic import band_expression
from lftools.processing_provider.Relief_DEMdownloader import DEMdownloader
from qgis.core import QgsExpression
import hashlib
import shutil

registry=app.processingRegistry()
provider=LFToolsProvider()
try:
    assert registry.addProvider(provider)
    print(Qgis.QGIS_VERSION,len(provider.algorithms()),flush=True)
    for key in ('resources','rinexconverter','gnssreport','ppp','pos2layer'):
        assert registry.algorithmById('lftools:'+key)
    manager=ResourceManager(profile)
    origin=ResourceManager(sys.argv[2])
    assert not geomag.installed(date(2025,1,1))
    for year,ref in [(2020,-1.28),(2025,1.28)]:
        key='wmm'+str(year)
        folder=Path(tmp.name)/key
        folder.mkdir()
        shutil.copy2(origin.locate(key)[0],folder)
        manager.install(key,offline=folder)
        day=date(year,1,1)
        actual=geomag.declination(80,0,0,day)
        assert abs(actual-ref)<.005,(actual,ref)
        print(key,actual,flush=True)
        expression=QgsExpression(f'magneticdec(0,80,0,{year},1,1)')
        value=expression.evaluate()
        assert value==actual,(expression.parserErrorString(),expression.evalErrorString(),value)
    assert not geomag.installed(date(2019,12,31)) and not geomag.installed(date(2030,1,1))
    assert geomag.model_for(date(2024,12,31)).epoch==2020
    for day in (date(2024,2,29),date(2028,2,29),date(2029,12,31)):
        d,v=geomag.annual_change(geomag.model_for(day),-7,-35,day)
        assert abs(v)<5
    assert band_expression('b10 - 2*b1',{'b1':3,'b10':9})==3
    try:
        band_expression('abs(b1)',{'b1':3})
    except ValueError:
        pass
    else:
        raise AssertionError()
    assert AjustVertical([((1,2,10),9)],0)[1] == [None]
    assert len(AjustVertical([((1,2,10),9),((0,1,8),6)],0)[1]) == 2
    assert AjustVertical([((0,0,1),0),((1,0,2),0),((0,1,3),0)],1)[0]
    fb=QgsProcessingFeedback()
    for url in ('http://github.com/','https://example.org/'):
        try:
            list(download(url,100,fb))
        except ValueError:
            pass
        else:
            raise AssertionError()
    if '--online' in sys.argv:
        entry=manager.entries['wmm2025']['files'][0]
        content=b''.join(download(entry['url'],entry['size'],fb))
        assert hashlib.sha256(content).hexdigest()==entry['sha256']
        print('WMM HTTPS SHA-256 OK',flush=True)
        url=DEMdownloader.gem15_item_url(-35,-7)
        print(url,flush=True)
        data=b''.join(download(url,8388608,fb,('storage.googleapis.com',)))
        assert b'assets' in data
        print('STAC OK',flush=True)
    manager.locate('wmm2025')[0].write_bytes(b'invalid')
    assert not geomag.installed(date(2025,1,1))
    print('OK',flush=True)
finally:
    registry.removeProvider(provider)
    app.exitQgis()
    tmp.cleanup()
