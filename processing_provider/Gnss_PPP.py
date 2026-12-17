"""Static PPP in the native product frame."""
from pathlib import Path
from qgis.core import (Qgis, QgsSettings, QgsApplication, QgsProcessingAlgorithm, QgsProcessingException,
                       QgsProcessingParameterFile as File, QgsProcessingParameterBoolean as Bool,
                       QgsProcessingParameterNumber as Number, QgsProcessingParameterEnum as Enum,
                       QgsProcessingOutputFolder, QgsProcessingOutputFile)
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtCore import QUrl
from lftools.geocapt.imgs import Imgs
from lftools.geocapt.resource_manager import ResourceManager, Cancelled
from lftools.geocapt.ppp import process, ORBIT_MODES, TROPOSPHERE
from lftools.geocapt.ppp_signals import FREQUENCIES, IONOSPHERE
from lftools.geocapt.ppp_frames import FRAMES
from lftools.translations.translate import translate
from lftools.geocapt.network import download


class PPP(QgsProcessingAlgorithm):
    figure = 'images/tutorial/gnss_ppp.jpg'
    SETTINGS = 'lftools/ppp/'
    LOC = QgsApplication.locale()[:2]

    def tr(self, *strings):
        return translate(strings, self.LOC)

    def createInstance(self):
        return PPP()

    def name(self):
        return 'ppp'

    def displayName(self):
        return self.tr('Precise Point Positioning (PPP)', 'Posicionamento por Ponto Preciso (PPP)')

    def group(self):
        return self.tr('GNSS')

    def groupId(self):
        return 'gnss'

    def tags(self):
        return 'GPS,PPP,RTKLIB,rnx2rtkp,RINEX,IGS,SP3,CLK,ANTEX,estático,static'.split(',')

    def icon(self):
        return QIcon(str(Path(__file__).resolve().parents[1] / 'images/satellite.png'))

    def shortHelpString(self):
        image = QUrl.fromLocalFile(str(Path(__file__).resolve().parents[1] / self.figure)).toString()
        lines = [
            self.tr('Precise Point Positioning (PPP) determines the coordinates of a stationary base receiver by post-processing its observations with precise satellite orbits and clocks. No second receiver is needed.',
                    'O Posicionamento por Ponto Preciso (PPP) determina as coordenadas de uma estação base pelo pós-processamento das observações de um receptor fixo, com órbitas e relógios precisos dos satélites. Dispensa um segundo receptor.'),
            '<div align="center"><img src="{}" width="222"></div>'.format(image),
            self.tr('<b>Getting started</b><br>Install RTKLIB-EX 2.5.1 in Download and install resources. Choose an uncompressed RINEX 2 or 3 OBS file for one GPS day and an output folder. Leave NAV empty to search locally, in the cache and online.',
                    '<b>Como começar</b><br>Instale o RTKLIB-EX 2.5.1 em Download e instalação de recursos. Selecione o RINEX OBS 2 ou 3 descompactado de um único dia GPS e a pasta de saída. Deixe NAV vazio para procurar na pasta, no cache e na internet.'),
            self.tr('<b>Antenna</b><br>Enter the vertical distance from the marker to the antenna reference point (ARP), or leave blank to use the header value. ANTEX applies receiver calibration when available.',
                    '<b>Antena</b><br>Informe a distância vertical do marco ao ponto de referência da antena (ARP) ou deixe em branco para usar a altura do cabeçalho. ANTEX aplica a calibração do receptor quando disponível.'),
            self.tr('<b>Defaults</b><br>All constellations are allowed. Only usable satellites contribute. The algorithm selects frequencies by code and phase availability, estimates zenith delay (ZTD), applies a 10° mask and combines forward and backward solutions.',
                    '<b>Processamento padrão</b><br>Todas as constelações ficam habilitadas. Só entram satélites com dados utilizáveis. A ferramenta escolhe as frequências pela disponibilidade de código e fase, estima o atraso zenital (ZTD), usa máscara de 10° e combina as soluções nos dois sentidos do tempo.'),
            self.tr('<b>Advanced</b><br>Adjust signals, atmospheric models and products. Automatic mode uses a local SP3/CLK pair if supplied, otherwise IGS for GPS alone and ESA for other systems. Cache comes first. Final products take priority over rapid products in each search. Broadcast orbits reduce accuracy and disable frame transformation.',
                    '<b>Parâmetros avançados</b><br>Ajuste sinais, atmosfera e produtos. No automático, um par SP3/CLK informado tem prioridade. Sem ele, usa-se IGS para GPS isolado e ESA nos demais casos. A busca começa no cache e prioriza produtos finais sobre rápidos em cada consulta. Órbitas transmitidas limitam a acurácia e desativam a transformação de referencial.'),
            self.tr('<b>Results</b><br>POS retains the orbit frame at the survey epoch. The selected frame applies to CSV and JSON. Use POS file (.pos) to layer for velocity and height models.',
                    '<b>Resultados</b><br>O POS mantém o referencial das órbitas na época do levantamento. O referencial escolhido vale para CSV e JSON. Para aplicar modelos de velocidade e altitude, use POS para camada.'),
        ]
        course = self.tr('Sign up for the GNSS with RTKLib and QGIS course',
                         'Inscreva-se no curso de GNSS com RTKLib e QGIS')
        author = self.tr('Author: Leandro Franca', 'Autor: Leandro França')
        footer = ('<p><b><a href="https://geoone.com.br/pvgnss/" target="_blank">{}</a>'
                  '<br><br>{}</b></p><div align="center">{}</div>').format(course, author, Imgs().social_BW)
        return '<p>' + '</p><p>'.join(lines) + '</p>' + footer

    EXTRA = 'GRECJ'
    CHOICES = {'TROPO': TROPOSPHERE, 'ORBIT': ORBIT_MODES, 'FRAME': FRAMES, 'FREQUENCY': FREQUENCIES,
               'IONO': IONOSPHERE, 'FILTER': ('combined', 'forward')}
    FILES = ('SP3', 'CLK', 'ATX', 'IONEX')
    SWITCHES = ('RECEIVER', 'OFFLINE')

    def restore_preferences(self):
        # GUI overrides leave omitted parameters in scripts/models deterministic.
        settings = QgsSettings()
        extra = str(settings.value(self.SETTINGS + 'CONSTELLATIONS', ''))
        if not extra and settings.contains(self.SETTINGS + 'SYSTEMS'):
            extra = 'G' + str(settings.value(self.SETTINGS + 'SYSTEMS', ''))
        param = self.parameterDefinition('SYSTEMS')
        if extra and hasattr(param, 'setGuiDefaultValueOverride'):
            param.setGuiDefaultValueOverride([i for i, k in enumerate(self.EXTRA) if k in extra])
        for key in (*self.CHOICES, *self.FILES, *self.SWITCHES, 'MASK'):
            path = self.SETTINGS + key
            if not settings.contains(path):
                continue
            p = self.parameterDefinition(key)
            try:
                value = settings.value(path)
                if key in self.CHOICES:
                    value = self.CHOICES[key].index(value)
                elif key in self.FILES:
                    if not value or not Path(value).is_file():
                        continue
                elif key in self.SWITCHES:
                    value = settings.value(path, type=bool)
                else:
                    value = float(value)
                    if not 0 <= value <= 60:
                        continue
                if hasattr(p, 'setGuiDefaultValueOverride'):
                    p.setGuiDefaultValueOverride(value)
            except (OSError, TypeError, ValueError, OverflowError):
                continue

    def save_preferences(self, parameters, context):
        settings = QgsSettings()
        if 'SYSTEMS' in parameters:
            selected = self.parameterAsEnums(parameters, 'SYSTEMS', context)
            settings.setValue(self.SETTINGS + 'CONSTELLATIONS', ''.join(self.EXTRA[i] for i in selected))
        for key, options in self.CHOICES.items():
            if key == 'ORBIT' and self.parameterAsEnum(parameters, key, context) == 2:
                # Require explicit opt-in for the experimental broadcast fallback.
                continue
            if key in parameters:
                settings.setValue(self.SETTINGS + key, options[self.parameterAsEnum(parameters, key, context)])
        for key in self.SWITCHES:
            if key in parameters:
                settings.setValue(self.SETTINGS + key, self.parameterAsBool(parameters, key, context))
        if 'MASK' in parameters:
            settings.setValue(self.SETTINGS + 'MASK', self.parameterAsDouble(parameters, 'MASK', context))
        for key in self.FILES:
            if key in parameters:
                name = self.parameterAsFile(parameters, key, context)
                if name:
                    settings.setValue(self.SETTINGS + key, name)
                else:
                    settings.remove(self.SETTINGS + key)

    def initAlgorithm(self, config=None):
        self.addParameter(File('OBS', 'RINEX OBS'))
        self.addParameter(File('NAV', 'RINEX NAV', optional=True))
        double = Qgis.ProcessingNumberParameterType.Double
        self.addParameter(Number('HEIGHT', self.tr('Marker to ARP (m)', 'Altura do marco ao ARP (m)'),
                                 type=double, optional=True, minValue=0))
        self.addParameter(Bool('RECEIVER', self.tr('Use receiver ANTEX', 'Usar ANTEX do receptor'), defaultValue=True))
        self.addParameter(File('FOLDER', self.tr('Permanent output folder', 'Pasta permanente de saída'),
                               behavior=File.Behavior.Folder))

        def advanced(p):
            p.setFlags(p.flags() | Qgis.ProcessingParameterFlag.Advanced)
            self.addParameter(p)

        advanced(Enum('SYSTEMS', self.tr('Selected constellations', 'Constelações selecionadas'),
            options=['GPS', 'GLONASS', 'Galileo', 'BeiDou', 'QZSS'],
            allowMultiple=True, defaultValue=list(range(5))))
        advanced(Enum('ORBIT', self.tr('Orbit and clock source', 'Fonte das órbitas e relógios'),
            options=[self.tr('Automatic (IGS for GPS, ESA for multi-GNSS)', 'Automática (IGS para GPS, ESA para múltiplas constelações)'),
                     'ESA', self.tr('Broadcast only (offline)', 'Somente transmitidas (BRDC, offline)'),
                     'IGS', 'CODE / MGEX', 'GFZ', self.tr('Local SP3 and CLK', 'Arquivos locais SP3 e CLK')], defaultValue=0))
        advanced(Enum('FREQUENCY', self.tr('Frequencies', 'Frequências'),
            options=[self.tr('Automatic', 'Automática'), 'L1+L2', 'L1+L2+L3 (GPS L5)', 'L1', 'L1+L2+L3+L4'], defaultValue=0))
        advanced(Enum('FRAME', self.tr('Output reference frame', 'Referencial de saída'),
            options=[self.tr('Orbit frame (IGS/ITRF) at survey epoch', 'Referencial das órbitas (IGS/ITRF) na época da coleta'),
                     'SIRGAS2000', 'ITRF2014'], defaultValue=0))
        advanced(Enum('TROPO', self.tr('Tropospheric correction', 'Correção troposférica'),
            options=[self.tr('Estimate zenith delay (ZTD)', 'Estimar atraso zenital (ZTD)'),
                     self.tr('Estimate ZTD and gradients', 'Estimar ZTD e gradientes'), 'Saastamoinen', 'SBAS'], defaultValue=0))
        advanced(Bool('OFFLINE', self.tr('Local files and cache only', 'Usar somente arquivos locais e cache'), defaultValue=False))
        advanced(Enum('IONO', self.tr('Ionospheric correction', 'Correção ionosférica'),
            options=[self.tr('Automatic', 'Automática'), 'Broadcast', 'Iono-Free',
                     'Estimate STEC', 'IONEX TEC'], defaultValue=0))
        for key in self.FILES:
            advanced(File(key, key if key != 'ATX' else 'ANTEX (.atx)', optional=True))
        advanced(Number('MASK', self.tr('Elevation mask (degrees)', 'Máscara de elevação (graus)'),
                        type=double, defaultValue=10, minValue=0, maxValue=60))
        advanced(Enum('FILTER', self.tr('Solution filter', 'Filtro da solução'),
                      options=['Combined', 'Forward'], defaultValue=0))
        self.restore_preferences()
        self.addOutput(QgsProcessingOutputFolder('OUTPUT', self.tr('Processing folder', 'Pasta de processamento')))
        for key, label in [('POS', 'RTKLIB POS'), ('STATIC', 'RTKLIB static POS'), ('COORDINATES', 'CSV'), ('CONFIG', 'RTKLIB .conf'), ('LOG', 'Log'), ('REPORT', 'JSON')]:
            self.addOutput(QgsProcessingOutputFile(key, label))

    def processAlgorithm(self, parameters, context, feedback):
        manager = ResourceManager(QgsApplication.qgisSettingsDirPath(), feedback.isCanceled)
        def file(key):
            return self.parameterAsFile(parameters, key, context)

        def fetch(url, limit):
            return download(url, limit, feedback, ('igs.bkg.bund.de', 'files.igs.org', 'navigation-office.esa.int',
                'isdc-data.gfz.de', 'code.aiub.unibe.ch', 'www.aiub.unibe.ch', 'zhw-b.s3.cloud.switch.ch'))

        def warn():
            feedback.pushWarning(self.tr('No receiver ANTEX calibration applied. Check the antenna and height.',
                                         'Sem calibração ANTEX do receptor. Confira a antena e a altura.'))
        selected = self.parameterAsEnums(parameters, 'SYSTEMS', context)
        systems = ''.join(k for i,k in enumerate(self.EXTRA) if i in selected)
        if not systems:
            raise QgsProcessingException(self.tr('Select a constellation', 'Selecione uma constelação'))
        orbit = ORBIT_MODES[self.parameterAsEnum(parameters, 'ORBIT', context)]
        if orbit == 'broadcast':
            feedback.pushWarning(self.tr('Experimental BRDC uses local broadcast orbits and clocks. No precise products or frame transformation.',
                'BRDC experimental usa órbitas e relógios transmitidos locais. Sem produtos precisos ou transformação de referencial.'))
        frame = FRAMES[self.parameterAsEnum(parameters, 'FRAME', context)]

        if self.parameterAsEnum(parameters, 'FREQUENCY', context) == 3 and self.parameterAsEnum(parameters, 'IONO', context) in (2, 3):
            raise QgsProcessingException(self.tr('For L1 only, select Automatic, Broadcast or IONEX.',
                                                 'Para L1 isolada, selecione Automática, Broadcast ou IONEX.'))
        try:
            target, n = process(manager, file('OBS'), file('FOLDER'),
                {key.lower(): file(key) for key in ('NAV', *self.FILES)},
                self.parameterAsBool(parameters, 'OFFLINE', context),
                self.parameterAsBool(parameters, 'RECEIVER', context),
                self.parameterAsDouble(parameters, 'HEIGHT', context)
                if self.parameterAsString(parameters, 'HEIGHT', context).strip() else None,
                self.parameterAsDouble(parameters, 'MASK', context),
                self.parameterAsEnum(parameters, 'FILTER', context) == 1,
                fetch, feedback.pushInfo, warn, feedback.setProgress,
                self.parameterAsEnum(parameters, 'FREQUENCY', context), frame,
                self.parameterAsEnum(parameters, 'IONO', context), systems, orbit,
                TROPOSPHERE[self.parameterAsEnum(parameters, 'TROPO', context)])
        except Cancelled:
            return {}
        except (ValueError, OSError, EOFError, IndexError, OverflowError, RuntimeError) as exc:
            raise QgsProcessingException(self.tr('Check RTKLIB, session coverage and GPS products',
                                                 'Verifique RTKLIB, cobertura da sessão e produtos GPS') + ' — ' + str(exc)) from exc
        self.save_preferences(parameters, context)
        feedback.pushInfo('{} · {}'.format('BRDC experimental' if orbit == 'broadcast' else 'PPP (Q=6)', n))
        feedback.setProgress(100)
        proc = target / 'processing'
        return dict(OUTPUT=str(target), COORDINATES=str(target / 'coordinates.csv'),
                    STATIC=str(target / 'static.pos'), POS=str(target / 'solution.pos'), CONFIG=str(proc / 'ppp.conf'),
                    LOG=str(proc / 'processing.log'), REPORT=str(proc / 'report.json'))
