"""QGIS launcher arguments: profile, M001 static, PBJP series, IBGE POS, destination."""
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
    alg=registry.algorithmById('lftools:gnssreport')
    assert alg
    from lftools.processing_provider.Gnss_Report import GnssReport
    from lftools.geocapt.gnss_report import detect
    from unittest.mock import Mock
    import processing
    from qgis.PyQt import sip
    processing.createAlgorithmDialog.__globals__['iface']=Mock(mainWindow=lambda:None)
    dlg=processing.createAlgorithmDialog(alg.id())
    app.processEvents()
    sip.delete(dlg)
    m,pb,ibge,dest=map(Path,sys.argv[2:])
    dest.mkdir(exist_ok=True)
    def run(file,name,loc='pt',**kwargs):
        GnssReport.LOC=loc
        out=dest/(name+'.html')
        fb=QgsProcessingFeedback()
        ctx=QgsProcessingContext()
        result,ok=alg.create().run(dict(FILE=str(file),HTML=str(out),**kwargs),ctx,fb)
        assert ok,fb.textLog()
        html=out.read_text('utf8')
        print(Qgis.QGIS_VERSION,name,len(html),flush=True)
        return html
    grid='hgeoHNOR2025_Imbituba'
    html=run(m,'M001',VERTICAL=grid,VEMOS=3,NAME='M001')
    assert '462.4065' in html and '11' in html and 'report.json' in html and 'VEMOS2009' in html and 'σ modelo (m) · grade' in html
    from qgis.core import QgsCoordinateTransform, QgsCoordinateReferenceSystem, QgsCoordinateTransformContext
    proj=QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4674'),
                                QgsCoordinateReferenceSystem('EPSG:31984'),QgsCoordinateTransformContext())
    assert html.count('scope="row"')==3 and '2000,4' in html
    assert all(v in html for v in ("±0,0047","±0,0145","±0,0143"))
    for lon,lat in [(-36.3604839175591,-6.508362739976797),(-36.36048311360867,-6.508365488674878)]:
        xy=proj.transform(lon,lat)
        for value in (xy.x(),xy.y()):
            assert f'{value:.3f}'.replace('.',',') in html
    assert run(m,'M001_native').count('scope="row"')==2
    assert 'static.pos' in run(pb,'PBJP',VERTICAL=grid,VEMOS=1)
    summary=run(ibge,'IBGE',MODE=1,VERTICAL=grid,SIGMA=0.08)
    assert all(v in summary for v in ("0.0800","±0,002","±0,011","±0,006"))
    for mode,expected in [('Static',2),('PPP Static',1),('Kinematic',4),('PPP Kinematic',3),('Moving-Base',4),('Single',0)]:
        assert detect({'pos mode':mode})==expected
    synthetic=Path(tmp.name)/'fixture.pos'
    original=m.with_name('solution.pos').read_text('ascii').splitlines()[:520]
    for mode in ('Kinematic','Static','PPP Kinematic'):
        synthetic.write_text(chr(10).join(original).replace('PPP Static',mode),'ascii')
        html=run(synthetic,mode,NAME='<test>')
        assert ('Trajetória local' in html)==('Kinematic' in mode)
        assert '&lt;test&gt;' in html and 'report.json' not in html
    from datetime import datetime, timedelta
    from math import sin
    lines=['% pos mode  : Kinematic','%  GPST latitude(deg) longitude(deg) height(m) Q ns sdn(m) sde(m) sdu(m)']
    for i in range(600):
        if 200<=i<220:
            continue
        stamp=datetime(2026,1,1)+timedelta(seconds=i)
        q=1 if i%90>9 else 2
        lines.append(f'{stamp:%Y/%m/%d %H:%M:%S} {-7+0.00015*sin(i/50)} {-35+i/400000} {40+sin(i/60)} {q} {10+i%6} 0.01 0.02 {0.02*q}')
    synthetic.write_text(chr(10).join(lines),'ascii')
    html=run(synthetic,'Simulado',NAME='SIMULAÇÃO · Trajetória RTK')
    assert '21 s' in html and '580' in html and 'FIX' in html and 'FLOAT' in html and 'UTM' not in html
    assert 'Informe de procesamiento GNSS' in run(synthetic,'ES','es')
    assert 'GNSS processing report' in run(synthetic,'EN','en')
    en=run(m,'M001_EN','en',VERTICAL=grid,VEMOS=3,NAME='M001')
    es=run(m,'M001_ES','es',VERTICAL=grid,VEMOS=3,NAME='M001')
    for expected in ('Survey epoch','Reference epoch','95% precision','±0.0047','GNSS filter','Combined with phase reset','Estimated zenith total delay'):
        assert expected in en,expected
    for expected in ('Levantamiento','Referencia','Precisión al 95 %','±0,0047','462,4065','100,0 %','Filtro GNSS','Combinado con reinicio de fase','Retardo cenital total estimado','Efemérides precisas'):
        assert expected in es,expected
    for unexpected in ('Filtrar','Topografía','Estimate ZTD','PPP Static','Levantamento','Combined-Phase Reset','Posicionamento'):
        assert unexpected not in es,unexpected
    for loc,mode,help_text in [('en','Detect automatically','Optional models'),('es','Detectar automáticamente','Modelos opcionales'),('pt','Automático','Modo')]:
        GnssReport.LOC=loc
        instance=alg.create()
        assert instance.parameterDefinition('MODE').options()[0]==mode
        from qgis.PyQt.QtGui import QImage
        assert 'gnss_report.jpg' in instance.shortHelpString()
        assert QImage(str(root/'images/tutorial/gnss_report.jpg')).width()==666
        assert help_text.lower() in instance.shortHelpString().lower()
    import ast
    dictionary=ast.parse((root/'translations/dictionary.py').read_text('utf8')).body[0].value
    terms=ast.literal_eval(dictionary)
    for module in ('geocapt/gnss_report.py','processing_provider/Gnss_Report.py'):
        for call in ast.walk(ast.parse((root/module).read_text('utf8'))):
            if isinstance(call,ast.Call) and ast.unparse(call.func) in ('self.tr','t'):
                key=call.args[0].value
                assert terms[key]['es'].strip() and sum(k.value==key for k in dictionary.keys)==1,key
    registry.removeProvider(provider)
app.exitQgis()
tmp.cleanup()
