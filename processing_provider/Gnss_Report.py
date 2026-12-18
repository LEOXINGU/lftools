"""Processing interface for standalone GNSS reports."""
from pathlib import Path
from qgis.core import (Qgis, QgsApplication, QgsProcessingAlgorithm, QgsProcessingException,
    QgsProcessingParameterEnum as Enum, QgsProcessingParameterFile as File,
    QgsProcessingParameterNumber as Number, QgsProcessingParameterString as String,
    QgsProcessingParameterFileDestination as Destination)
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtCore import QUrl
from lftools.geocapt.gnss_report import build
from lftools.geocapt.imgs import Imgs
from lftools.geocapt.pos_models import available, Grid
from lftools.geocapt.resource_manager import ResourceManager, Cancelled
from lftools.translations.translate import translate


class GnssReport(QgsProcessingAlgorithm):
    LOC = QgsApplication.locale()[:2]

    def tr(self, en, pt):
        return translate((en,pt),self.LOC)

    def name(self):
        return 'gnssreport'

    def displayName(self):
        return self.tr('GNSS processing report','Relatório de processamento GNSS')

    def group(self):
        return 'GNSS'

    def groupId(self):
        return 'gnss'

    def createInstance(self):
        return GnssReport()

    def tags(self):
        return 'GNSS,RTKLIB,RTKPOST,PPP,IBGE,RTK,PPK,POS,HTML,kinematic,static,VEMOS,hgeoHNOR,EGM,GeoOne'.split(',')

    def icon(self):
        return QIcon(str(Path(__file__).resolve().parents[1]/'images/satellite.png'))

    def shortHelpString(self):
        path = Path(__file__).resolve().parents[1] / 'images/tutorial/gnss_report.jpg'
        image = QUrl.fromLocalFile(str(path)).toString()
        paragraphs = [
            self.tr('Creates an HTML report from an RTKLIB or IBGE-PPP .pos file with latitude, longitude and ellipsoidal height.',
                    'Gera um relatório HTML a partir de um arquivo .pos do RTKLIB ou do IBGE-PPP com latitude, longitude e altitude geométrica.'),
            '<div align="center"><img width="222" src="{}"></div>'.format(image),
            self.tr('<b>Positioning mode</b><br>Static reports show station coordinates and precision. Kinematic reports show the trajectory and solution quality over time. Select the mode if the header omits it.',
                    '<b>Modo de posicionamento</b><br>O estático mostra as coordenadas e a precisão da estação. O cinemático mostra a trajetória e a qualidade das soluções ao longo do tempo. Se o cabeçalho não indicar o modo, selecione-o manualmente.'),
            self.tr('<b>LFTools files</b><br>Keep solution.pos and static.pos together. The tool reads processing/report.json automatically when available. Without a matching static solution, it uses the last epoch.',
                    '<b>Arquivos do LFTools</b><br>Mantenha solution.pos e static.pos na mesma pasta. A ferramenta lê processing/report.json automaticamente, quando disponível. Sem solução estática correspondente, usa a última época.'),
            self.tr('<b>Optional models</b><br>Confirm the input reference frame. VEMOS propagates horizontal coordinates to epoch 2000.4. For heights, leave the uncertainty field blank to use the model grid when available.',
                    '<b>Modelos opcionais</b><br>Confirme o referencial de entrada. O VEMOS reduz as coordenadas horizontais à época 2000,4. Para usar a grade de incerteza do modelo altimétrico, quando disponível, deixe a precisão em branco.'),
        ]
        course = self.tr('Enrol in the GNSS course with RTKLIB and QGIS',
                         'Inscreva-se no curso de GNSS com RTKLib e QGIS')
        author = self.tr('Author: Leandro França', 'Autor: Leandro França')
        footer = ('<b><a href="https://geoone.com.br/pvgnss/">{}</a><br>{}</b>'
                  '<div align="center">{}</div>').format(course, author, Imgs().social_BW)
        return '<p>' + '</p><p>'.join(paragraphs) + '</p>' + footer

    def initAlgorithm(self,config=None):
        self.addParameter(File('FILE',self.tr('POS file (.pos)','Arquivo POS (.pos)'),fileFilter='POS (*.pos *.POS)'))
        auto=self.tr('Detect automatically','Automático')
        self.addParameter(Enum('MODE',self.tr('Positioning mode','Modo de posicionamento'),
            options=[auto,self.tr('Static PPP','PPP estático'),self.tr('Static relative positioning','Relativo estático'),
                     self.tr('Kinematic PPP','PPP cinemático'),self.tr('Kinematic relative positioning','Relativo cinemático'),
                     self.tr('Other kinematic modes','Outro cinemático')],defaultValue=0))
        self.addParameter(Enum('FRAME',self.tr('Input reference frame','Referencial de entrada'),
            options=[auto,'SIRGAS2000','IGS20 → SIRGAS2000','IGc20 → SIRGAS2000','IGb20 → SIRGAS2000'],defaultValue=0))
        self.addParameter(Enum('VEMOS',self.tr('Velocity model','Modelo de velocidades'),
            options=[self.tr('None','Nenhum'),'VEMOS2022','VEMOS2017','VEMOS2009'],defaultValue=0))
        self.models=available(ResourceManager(QgsApplication.qgisSettingsDirPath()))
        param=Enum('VERTICAL',self.tr('Installed height model','Modelo altimétrico instalado'),
                   options=['—',*self.models],defaultValue='—')
        param.setUsesStaticStrings(True)
        self.addParameter(param)
        self.addParameter(Number('SIGMA',self.tr('Height model uncertainty (1σ, m)','Precisão do modelo altimétrico (1σ, m)'),
            type=Number.Type.Double, optional=True,minValue=0))
        self.addParameter(String('NAME',self.tr('Station or survey','Estação ou levantamento'),optional=True))
        param=File('JSON','report.json',fileFilter='JSON (*.json)',optional=True)
        param.setFlags(param.flags() | Qgis.ProcessingParameterFlag.Advanced)
        self.addParameter(param)
        self.addParameter(Destination('HTML',self.displayName(),'HTML (*.html)'))

    def processAlgorithm(self,parameters,context,feedback):
        def option(k):
            return self.parameterAsEnum(parameters,k,context)
        def string(k):
            return self.parameterAsString(parameters,k,context).strip()
        path=Path(self.parameterAsFile(parameters,'FILE',context))
        out=Path(self.parameterAsFileOutput(parameters,'HTML',context))
        extra=self.parameterAsFile(parameters,'JSON',context)
        model=(None,'VEMOS2022','VEMOS2017','VEMOS2009')[option('VEMOS')]
        frame=('auto','SIRGAS2000','IGS20','IGc20','IGb20')[option('FRAME')]
        vertical=string('VERTICAL')
        vertical=None if vertical in ('','—') else vertical
        sigma=self.parameterAsDouble(parameters,'SIGMA',context) if string('SIGMA') else None
        try:
            if out.suffix.lower() not in ('.html','.htm') or out.resolve()==path.resolve():
                raise ValueError('HTML')
            grids=[]
            if vertical:
                resources=ResourceManager(QgsApplication.qgisSettingsDirPath(),feedback.isCanceled)
                files=resources.locate(self.models[vertical])
                if not files:
                    raise ValueError(vertical)
                grids=[Grid(f) for f in files]
            html=build(path,Path(extra) if extra else None,option('MODE'),frame,model,vertical,grids,
                       sigma,string('NAME'),self.LOC if self.LOC in ('pt','es') else 'en',self.tr,feedback)
            if feedback.isCanceled():
                return {}
            out.write_text(html,encoding='utf8')
            feedback.setProgress(100)
            return {'HTML':str(out)}
        except Cancelled:
            return {}
        except (ValueError,KeyError,RuntimeError,OSError,TypeError,AttributeError) as exc:
            raise QgsProcessingException(str(exc)) from exc

