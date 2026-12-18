"""Explicit resource installation. Never called during plugin initialization."""
from html import escape
from pathlib import Path

from qgis.core import (Qgis, QgsApplication, QgsProcessingAlgorithm,
                       QgsProcessingException, QgsProcessingParameterBoolean,
                       QgsProcessingParameterFile, QgsProcessingOutputString)
from qgis.PyQt.QtCore import QUrl
from lftools.geocapt.network import download
from qgis.PyQt.QtGui import QIcon
from lftools.geocapt.imgs import Imgs
from lftools.geocapt.resource_manager import ResourceManager, Cancelled
from lftools.translations.translate import translate


class Resources(QgsProcessingAlgorithm):
    LOC = QgsApplication.locale()[:2]
    ENGINES = (('rtklib-ex', 'RTKLIB-EX 2.5.1'), ('rnxcmp', 'RNXCMP 4.2.0'))
    PROJECTS = {
        'rtklib-ex': 'https://github.com/rtklibexplorer/RTKLIB',
        'rnxcmp': 'https://terras.gsi.go.jp/ja/crx2rnx.html',
    }
    figure = 'images/tutorial/gnss_resources.jpg'
    txt_en = ('LFTools downloads and installs the selected GNSS programs and grids in the current QGIS profile. The links below are for reference only. '
              'RTKLIB is required only for tools that use convbin or rnx2rtkp. '
              'RNXCMP compresses and restores RINEX observations in Hatanaka format.')
    txt_pt = ('O LFTools baixa e instala os programas GNSS e as grades selecionadas no perfil atual do QGIS. Os links abaixo são apenas para consulta. '
              'Só as ferramentas que usam convbin ou rnx2rtkp dependem do RTKLIB. '
              'O RNXCMP compacta e restaura observações RINEX no formato Hatanaka.')

    def tr(self, *string):
        return translate(string, self.LOC)

    def createInstance(self):
        return Resources()

    def name(self):
        return 'resources'

    def displayName(self):
        return self.tr('Download and install resources', 'Download e instalação de recursos')

    def group(self):
        return self.tr('GNSS')

    def groupId(self):
        return 'gnss'

    def tags(self):
        return ('GeoOne,GNSS,GPS,RTKLIB,RTKLIB-EX,RNXCMP,RINEX,Hatanaka,convbin,rnx2rtkp,'
                'crx2rnx,rnx2crx,download,baixar,descargar,instalar,install,resources,recursos,'
                'offline,modelos,models,geoid,geoide,IBGE,hgeoHNOR,MAPGEO,EGM').split(',')

    def icon(self):
        return QIcon(str(Path(__file__).resolve().parents[1] / 'images/satellite.png'))

    def shortHelpString(self):
        mgr = ResourceManager(QgsApplication.qgisSettingsDirPath())
        image = QUrl.fromLocalFile(str(Path(__file__).resolve().parents[1] / self.figure)).toString()
        lines = [self.tr(self.txt_en, self.txt_pt),
                 '<div align="center"><img src="{}" width="270"></div>'.format(escape(image)),
                 '<b>{} · {}</b>'.format(self.tr('GNSS programs', 'Programas GNSS'),
                                          escape(mgr.native_target()))]
        for engine, title in self.ENGINES:
            entry = mgr.engine_entry(engine)
            if entry:
                lines.append('<a href="{}">{}</a> · {}'.format(
                    escape(self.PROJECTS[engine]), title, ', '.join(entry['commands'])))
            else:
                lines.append(title + ' — ' + self.tr('unavailable', 'sem pacote compatível'))
        lines.append(self.tr(
            'By default, Run downloads compatible packages, verifies SHA-256 and installs them without launching them. Valid installations are reused. Uncheck the first option to install models only.',
            'Por padrão, Executar baixa os pacotes compatíveis, verifica o SHA-256 e instala os programas sem iniciá-los. Instalações válidas são reutilizadas. Para instalar só modelos, desmarque a primeira opção.'))
        lines.append('<b>' + self.tr('Advanced options', 'Opções avançadas') + '</b>')
        if mgr.engine_entry('rtklib-ex'):
            lines.append(self.tr(
                'For manual installation, uncheck the download option and select a trusted RTKLIB ZIP containing convbin and rnx2rtkp. Other builds are stored separately without verification of origin or version.',
                'Para instalar manualmente, desmarque o download e selecione um ZIP confiável do RTKLIB com convbin e rnx2rtkp. Outros pacotes ficam separados, sem confirmação de origem ou versão.'))
        lines.append(self.tr(
            'For offline models, select the folder with TIF and COF files, including uncertainty grids. To install programs only, uncheck all models.',
            'Para usar modelos offline, indique a pasta com os arquivos TIF e COF, incluindo as grades de incerteza. Para instalar só os programas, desmarque os modelos.'))
        course = self.tr('Sign up for the GNSS with RTKLib and QGIS course',
                         'Inscreva-se no curso de GNSS com RTKLib e QGIS')
        author = self.tr('Author: Leandro Franca', 'Autor: Leandro França')
        footer = ('<div align="left"><p><b><a href="https://geoone.com.br/pvgnss/" '
                  'target="_blank">{}</a><br><br>{}</b></p><div align="center">{}</div></div>').format(
                      course, author, Imgs().social_BW)
        return '<p>' + '</p><p>'.join(lines) + '</p>' + footer

    def initAlgorithm(self, config=None):
        manager = ResourceManager(QgsApplication.qgisSettingsDirPath())
        available = [title for engine, title in self.ENGINES if manager.engine_entry(engine)]
        if available:
            self.addParameter(QgsProcessingParameterBoolean(
                'INSTALL_ENGINES', self.tr('Download and install ', 'Baixar e instalar ') +
                self.tr(' and ', ' e ').join(available), defaultValue=True))
        for key, item in manager.entries.items():
            if item['category'] == 'engine':
                continue
            size = sum(f['size'] for f in item['files'])
            label = item['files'][0]['name'].rsplit('.', 1)[0]
            label = label.replace('_2_5min', ' 2.5′' if self.LOC == 'en' else ' 2,5′')
            label = label.replace('min', '′').replace('_', ' — ' if key.startswith('hgeo') else ' ')
            amount = size / (1000000 if size >= 1000000 else 1000)
            unit = 'MB' if size >= 1000000 else 'kB'
            value = '{:.1f}'.format(amount)
            if self.LOC in ('pt', 'es'):
                value = value.replace('.', ',')
            if len(item['files']) > 1:
                label += self.tr(' + uncertainty', ' + incerteza')
            default = key in ('egm96_15min',
                              'hgeohnor2025_imbituba',
                              'hgeohnor2025_santana')
            self.addParameter(QgsProcessingParameterBoolean(
                key.upper(), '{} ({} {})'.format(label, value, unit), defaultValue=default))
        advanced = [QgsProcessingParameterFile(
            'OFFLINE', self.tr('Folder with previously downloaded models',
                               'Pasta com modelos previamente baixados'),
            behavior=QgsProcessingParameterFile.Behavior.Folder, optional=True)]
        if manager.engine_entry('rtklib-ex'):
            advanced.append(QgsProcessingParameterFile(
                'RTKLIB_ZIP', self.tr('Local RTKLIB ZIP (manual installation)',
                                     'ZIP local do RTKLIB (instalação manual)'),
                extension='zip', optional=True))
        for param in advanced:
            param.setFlags(param.flags() | Qgis.ProcessingParameterFlag.Advanced)
            self.addParameter(param)
        self.addParameter(QgsProcessingParameterBoolean(
            'FORCE', self.tr('Reinstall', 'Reinstalar'), defaultValue=False))
        self.addOutput(QgsProcessingOutputString('SUMMARY', self.tr('Summary', 'Resumo')))

    def processAlgorithm(self, parameters, context, feedback):
        mgr = ResourceManager(QgsApplication.qgisSettingsDirPath(), feedback.isCanceled)
        folder = self.parameterAsFile(parameters, 'OFFLINE', context) or None
        force = self.parameterAsBool(parameters, 'FORCE', context)
        keys = [k for k, v in mgr.entries.items() if v['category'] != 'engine'
                and self.parameterAsBool(parameters, k.upper(), context)]
        summary = []
        auto = bool(self.parameterDefinition('INSTALL_ENGINES')) and self.parameterAsBool(
            parameters, 'INSTALL_ENGINES', context)
        local = (self.parameterAsFile(parameters, 'RTKLIB_ZIP', context)
                 if self.parameterDefinition('RTKLIB_ZIP') else None)
        tasks = []
        for engine, title in self.ENGINES:
            archive = local if engine == 'rtklib-ex' else None
            if not auto and not archive:
                continue
            if not mgr.engine_entry(engine):
                feedback.pushWarning(title + ' — ' + mgr.native_target() + ' ' +
                                     self.tr('unavailable', 'sem pacote compatível'))
                continue
            tasks.append((engine, title, archive or None))
        total = len(tasks) + len(keys)
        if not total:
            raise QgsProcessingException(self.tr('Select a resource', 'Selecione um recurso'))
        feedback.pushInfo(self.tr('Catalog: ', 'Catálogo: ') + mgr.commit)
        for i, (engine, title, archive) in enumerate(tasks):
            label = self.tr('Local RTKLIB ZIP', 'ZIP local do RTKLIB') if archive else title
            feedback.pushInfo(label + ' · ' + mgr.native_target())
            try:
                state, path, digest = mgr.install_engine(
                    engine, archive=archive, force=force,
                    fetch=lambda url, limit: download(url, limit, feedback),
                    progress=lambda percent: feedback.setProgress((100*i + percent)/total))
            except Cancelled:
                return {'SUMMARY': ', '.join(summary)}
            except (ValueError, OSError) as exc:
                raise QgsProcessingException('{}: {}'.format(label, exc)) from exc
            if state == 'manual':
                message = self.tr('Manual RTKLIB installed separately. Origin and version unverified.',
                                  'RTKLIB manual instalado separadamente. Origem e versão não verificadas.')
                feedback.pushWarning(message)
            else:
                message = title + ' ' + (self.tr('installed', 'instalado') if state == 'installed'
                                         else self.tr('verified', 'verificado'))
            feedback.pushInfo(message + ' · ' + str(path))
            if digest:
                feedback.pushInfo('ZIP SHA-256: ' + digest)
            summary.append(message)
            feedback.setProgress(100*(i+1)/total)
        if keys:
            feedback.pushInfo(str(mgr.profile / 'lftools-resources' / 'models'))
        for i, key in enumerate(keys, start=len(tasks)):
            feedback.pushInfo(key + ' / ' + mgr.entries[key]['license'])
            try:
                changed = mgr.install(key, offline=folder, force=force,
                    fetch=lambda url, limit: download(url, limit, feedback),
                    progress=lambda percent: feedback.setProgress((100*i + percent)/total))
            except Cancelled:
                break
            except (ValueError, OSError) as exc:
                raise QgsProcessingException('{}: {}'.format(key, exc)) from exc
            state = self.tr('installed', 'instalado') if changed else self.tr('verified', 'verificado')
            summary.append(key + ' ' + state)
            feedback.pushInfo(summary[-1])
            feedback.setProgress(100*(i+1)/total)
        return {'SUMMARY': ', '.join(summary)}
