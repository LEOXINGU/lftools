"""GNSS processing algorithm for offline RINEX conversion."""
import json
from pathlib import Path
from zipfile import BadZipFile
from zlib import error as ZlibError

from qgis.core import (
    Qgis, QgsApplication, QgsProcessingAlgorithm, QgsProcessingException,
    QgsProcessingOutputFile, QgsProcessingOutputFolder,
    QgsProcessingOutputString, QgsProcessingParameterBoolean, QgsProcessingParameterEnum,
    QgsProcessingParameterFile, QgsProcessingParameterNumber, QgsProcessingParameterString,
)
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtGui import QIcon
from lftools.processing_provider.datetime_seconds import datetime_seconds
from lftools.geocapt.imgs import Imgs
from lftools.geocapt.resource_manager import ResourceManager, Cancelled
from lftools.geocapt.rinex import FORMATS, VERSIONS, convert
from lftools.translations.translate import translate


class RinexConverter(QgsProcessingAlgorithm):
    LOC = QgsApplication.locale()[:2]
    figure = 'images/tutorial/gnss_rinex.png'
    txt_en = 'Converts GNSS receiver files to RINEX and converts between supported RINEX versions. Automatically decompresses RINEX files compressed using the Hatanaka method (.crx and .YYd), including files in GZ, Z or single-file ZIP archives.'
    txt_pt = 'Converte arquivos de receptores GNSS para o formato RINEX e permite a conversão entre versões compatíveis desse formato. Descompacta automaticamente arquivos RINEX compactados pelo método Hatanaka (.crx e .YYd), inclusive em GZ, Z ou ZIP com um único arquivo.'
    SYSTEMS = ('G', 'R', 'E', 'C', 'J', 'S', 'I')

    def tr(self, *string):
        return translate(string, self.LOC)

    def createInstance(self):
        return RinexConverter()

    def name(self):
        return 'rinexconverter'

    def displayName(self):
        return self.tr("RINEX converter", "Conversor RINEX")

    def group(self):
        return self.tr('GNSS')

    def groupId(self):
        return 'gnss'

    def tags(self):
        return ('GeoOne,GNSS,GPS,RINEX,CRINEX,Hatanaka,CRX,RNX,OBS,NAV,RTKLIB,convbin,'
                'RNXCMP,crx2rnx,RTCM,UBX,JPS,SBF,PPK,PPP,converter,convertir,descompactar,descomprimir').split(',')

    def icon(self):
        return QIcon(str(Path(__file__).resolve().parents[1] / 'images/satellite.png'))

    def shortHelpString(self):
        image = QUrl.fromLocalFile(str(Path(__file__).resolve().parents[1] / self.figure)).toString()
        lines = [
            self.tr(self.txt_en, self.txt_pt),
            '<div align="center"><img src="{}" width="222"></div>'.format(image),
            self.tr("Automatic output keeps the input RINEX version or uses 3.05 for raw data. To restore only, keep the defaults. RINEX 4 and navigation-only input support preservation only.", "A saída automática preserva a versão RINEX original ou usa 3.05 para dados brutos. Para apenas descompactar, mantenha os padrões. RINEX 4 e arquivos somente de navegação permitem apenas preservação."),
            self.tr("Each run creates a new subfolder with the available OBS and NAV files, log and JSON report. Check signal changes before processing.", "Cada execução cria uma subpasta com os arquivos OBS e NAV disponíveis, log e relatório JSON. Confira possíveis alterações de sinais antes do processamento."),
            self.tr("Install RTKLIB-EX for conversion and RNXCMP for compact observations using Download and install resources. No automatic downloads.", "Use Download e instalação de recursos para instalar o RTKLIB-EX para conversão e o RNXCMP para observações compactadas. A ferramenta funciona offline."),
            self.tr("RTCM 2 and 3 are detected by content. Reference priority: manual GPS time, Polaris S100 filename (RTCM 3), RTCM 3 messages 1013 or 1029, then file modification time if enabled. Copies may have a different timestamp. Use decimal points and ASCII metadata.", "RTCM 2 e 3 são identificados pelo conteúdo. Ordem da referência: horário GPS manual, nome do Polaris S100 (RTCM 3), mensagens RTCM 3 do tipo 1013 ou 1029 e, se habilitada, data de modificação do arquivo. Cópias podem ter outra data. Use ponto decimal e metadados em ASCII."),
        ]
        course = self.tr('Sign up for the GNSS with RTKLib and QGIS course',
                         'Inscreva-se no curso de GNSS com RTKLib e QGIS')
        author = self.tr('Author: Leandro Franca', 'Autor: Leandro França')
        footer = ('<p><b><a href="https://geoone.com.br/pvgnss/" target="_blank">{}</a>'
                  '<br><br>{}</b></p><div align="center">{}</div>').format(course, author, Imgs().social_BW)
        return '<p>' + '</p><p>'.join(lines) + '</p>' + footer

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFile('INPUT', self.tr("GNSS file", "Arquivo GNSS")))
        formats = [self.tr("Automatic detection", "Detecção automática"), 'RINEX / CRINEX',
                   'u-blox UBX', 'RTCM 3', 'RTCM 2', 'NovAtel OEM', 'Septentrio SBF',
                   'Javad GREIS (JPS)', 'BINEX', 'Trimble RT17', 'SkyTraq', 'Swift SBP',
                   'Hemisphere', 'NVS', 'Unicore', 'Tersus']
        self.addParameter(QgsProcessingParameterEnum('FORMAT', self.tr("Input format", "Formato de entrada"),
                                                     options=formats, defaultValue=0))
        versions = [self.tr("Automatic (preserve RINEX / raw to 3.05)", "Automática (preservar RINEX / brutos para 3.05)"), *VERSIONS[1:]]
        self.addParameter(QgsProcessingParameterEnum('VERSION', self.tr("Output RINEX version", "Versão RINEX de saída"),
                                                     options=versions, defaultValue=0))
        self.addParameter(QgsProcessingParameterFile('FOLDER', self.tr("Permanent output folder", "Pasta permanente de saída"),
                          behavior=QgsProcessingParameterFile.Behavior.Folder))

        def advanced(param):
            param.setFlags(param.flags() | Qgis.ProcessingParameterFlag.Advanced)
            self.addParameter(param)

        for key, label in [
            ('REFERENCE', self.tr("RTCM reference date and time (GPST)", "Data e hora de referência RTCM (GPST)")),
            ('START', self.tr("Start (GPST)", "Início (GPST)")),
            ('END', self.tr("End (GPST)", "Fim (GPST)")),
        ]:
            advanced(datetime_seconds(key, label, optional=True))
        advanced(QgsProcessingParameterBoolean('USE_MTIME', self.tr("Use file modification time as a last resort for RTCM", "Usar data e hora de modificação do arquivo como último recurso para RTCM"), defaultValue=False))
        for key, label in [
            ('MARKER', self.tr("Station marker name", "Identificação do marco")),
            ('RECEIVER', self.tr("Receiver (serial/model/firmware)", "Receptor (série/modelo/firmware)")),
            ('ANTENNA', self.tr("Antenna (serial/model)", "Antena (série/modelo)")),
            ('HEN', self.tr("Antenna offset H/E/N (m)", "Deslocamento da antena H/E/N (m)")),
        ]:
            advanced(QgsProcessingParameterString(key, label, optional=True))
        advanced(QgsProcessingParameterNumber('INTERVAL', self.tr("Interval in seconds (0 preserves input)", "Intervalo em segundos (0 preserva o original)"),
            type=Qgis.ProcessingNumberParameterType.Double, minValue=0, maxValue=86400, defaultValue=0))
        advanced(QgsProcessingParameterNumber('TOLERANCE', self.tr('Sampling tolerance (s)', 'Tolerância da amostragem (s)'),
            type=Qgis.ProcessingNumberParameterType.Double, minValue=0.00001, maxValue=1, defaultValue=0.005))
        advanced(QgsProcessingParameterEnum('FREQ', self.tr("Frequency bands", "Bandas de frequência"),
            options=[self.tr("All supported bands", "Todas as bandas suportadas"), 'L1', 'L1 + L2', 'L1 + L2 + L5'], defaultValue=0))
        advanced(QgsProcessingParameterEnum('EXCLUDE', self.tr("Constellations to exclude", "Constelações a excluir"),
            options=['GPS', 'GLONASS', 'Galileo', 'BeiDou', 'QZSS', 'SBAS', 'NavIC'],
            allowMultiple=True, defaultValue=[], optional=True))
        advanced(QgsProcessingParameterBoolean('MANUAL', self.tr("Use manually imported RTKLIB (trusted sources only)", "Usar RTKLIB importado manualmente (somente fontes confiáveis)"), defaultValue=False))
        self.addOutput(QgsProcessingOutputFolder('OUTPUT', self.tr("Conversion folder", "Pasta da conversão")))
        self.addOutput(QgsProcessingOutputFile('OBS', 'RINEX OBS'))
        self.addOutput(QgsProcessingOutputFile('NAV', 'RINEX NAV'))
        self.addOutput(QgsProcessingOutputString('FILES', self.tr("All RINEX files", "Todos os arquivos RINEX")))
        self.addOutput(QgsProcessingOutputFile('LOG', 'Log'))
        self.addOutput(QgsProcessingOutputFile('REPORT', self.tr("Conversion report (JSON)", "Relatório de conversão (JSON)")))

    def processAlgorithm(self, parameters, context, feedback):
        manager = ResourceManager(QgsApplication.qgisSettingsDirPath(), feedback.isCanceled)
        settings = {k.lower(): self.parameterAsString(parameters, k, context).strip()
                    for k in ('MARKER', 'RECEIVER', 'ANTENNA', 'HEN')}
        for key in ('REFERENCE', 'START', 'END'):
            value = self.parameterAsDateTime(parameters, key, context)
            if value.isValid():
                settings[key.lower()] = value.toString('yyyy-MM-dd HH:mm:ss')
        settings.update(interval=self.parameterAsDouble(parameters, 'INTERVAL', context),
                        tolerance=self.parameterAsDouble(parameters, 'TOLERANCE', context),
                        freq=self.parameterAsEnum(parameters, 'FREQ', context),
                        use_mtime=self.parameterAsBool(parameters, 'USE_MTIME', context),
                        manual=self.parameterAsBool(parameters, 'MANUAL', context),
                        exclude=[self.SYSTEMS[i] for i in self.parameterAsEnums(parameters, 'EXCLUDE', context)]
                        if parameters.get('EXCLUDE') not in (None, '', [], ()) else [])
        src = self.parameterAsFile(parameters, 'INPUT', context)
        folder = self.parameterAsFile(parameters, 'FOLDER', context)
        if not folder or folder == 'TEMPORARY_OUTPUT':
            raise QgsProcessingException(self.tr("Select a permanent folder", "Selecione uma pasta permanente"))
        try:
            target, report = convert(manager, src, folder,
                FORMATS[self.parameterAsEnum(parameters, 'FORMAT', context)],
                VERSIONS[self.parameterAsEnum(parameters, 'VERSION', context)], settings, feedback.setProgress)
        except Cancelled:
            return {}
        except (OSError, ValueError, BadZipFile, EOFError, ZlibError, RuntimeError) as exc:
            hint = self.tr("Conversion failed", "Falha na conversão")
            if 'lftools:resources' in str(exc):
                hint = self.tr("Verify the programs in Download and install resources", "Verifique os programas em Download e instalação de recursos")
            if str(exc) == 'RINEX 4 / NAV: Auto':
                hint = self.tr('Choose automatic output without filters for RINEX 4 or NAV',
                               'Para RINEX 4 ou NAV, use saída automática sem filtros')
            elif str(exc).startswith('Format:'):
                hint = self.tr('Select the input format manually', 'Selecione o formato de entrada manualmente')
            elif str(exc) == 'ZIP: 1 file':
                hint = self.tr('Select a ZIP containing one GNSS file', 'Selecione um ZIP com um único arquivo GNSS')
            elif str(exc).startswith('RTCM:'):
                hint = self.tr('Set the RTCM reference time in Advanced options',
                               'Informe a data e hora de referência RTCM em Avançado')
            raise QgsProcessingException('{} — {}'.format(hint, exc)) from exc
        warnings = {
            'NO_NAV': self.tr("No navigation records available.", "Nenhum registro de navegação disponível."),
            'RINEX2': self.tr("RINEX 2 may omit signals and constellations.", "O RINEX 2 pode omitir sinais e constelações."),
            'EPOCH_COUNT': self.tr("Epoch count changed. Check filters and report.", "O número de épocas mudou. Confira os filtros e o relatório."),
            'RINEX_REENCODE': self.tr("Check observable codes and precision after conversion.", "Confira os códigos das observações e a precisão após a conversão."),
        }
        if 'reference_source' in report:
            origin = report['reference_source']
            if origin == 'mtime':
                source = self.tr("File modification time", "Data e hora de modificação do arquivo")
                feedback.pushWarning(self.tr("Using file modification time converted to GPS time. Check the survey date and time, especially for copied or compressed files.", "Usando a data de modificação convertida para tempo GPS. Confira a data e a hora do levantamento, principalmente em arquivos copiados ou compactados."))
            elif origin.startswith('rtcm'):
                source = self.tr("Internal RTCM message", "Mensagem interna RTCM") + ' ' + origin[4:]
            elif origin == 'filename':
                source = self.tr('Approximate reference from filename', 'Referência aproximada pelo nome do arquivo')
            else:
                source = self.tr('Manual reference', 'Referência manual')
            feedback.pushInfo('{} · {} · {}'.format(report['format'].upper(), source, report['settings']['reference']))
        for key in report['warnings']:
            feedback.pushWarning(warnings[key])
        paths = {'OUTPUT': str(target), 'LOG': str(target / 'conversion.log'),
                 'REPORT': str(target / 'report.json')}
        for name, data in report['files'].items():
            feedback.pushInfo('{} · RINEX {} · {}'.format(name, data['version'], data['records']))
            paths.setdefault('OBS' if data['type'] == 'O' else 'NAV', str(target / name))
        paths['FILES'] = json.dumps([str(target / n) for n in report['files']], ensure_ascii=False)
        return paths

