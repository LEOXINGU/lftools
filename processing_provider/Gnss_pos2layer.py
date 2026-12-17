# -*- coding: utf-8 -*-

"""
Gnss_pos2layer.py
***************************************************************************
*                                                                         *
*   This program is free software; you can redistribute it and/or modify  *
*   it under the terms of the GNU General Public License as published by  *
*   the Free Software Foundation; either version 2 of the License, or     *
*   (at your option) any later version.                                   *
*                                                                         *
***************************************************************************
"""
__author__ = 'Leandro França'
__date__ = '2022-06-13'
__copyright__ = '(C) 2022, Leandro França'

from qgis.PyQt.QtCore import QMetaType
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsFeature,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsPoint,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingLayerPostProcessorInterface,
    QgsProcessingParameterCrs,
    QgsProcessingParameterEnum,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFile,
    QgsProcessingParameterNumber,
    QgsProcessingUtils,
    QgsRuleBasedRenderer,
    QgsSymbol,
)
from lftools.geocapt.imgs import Imgs
from lftools.translations.translate import translate
from lftools.geocapt.pos_models import Grid, adjust, available
from lftools.geocapt.resource_manager import ResourceManager, Cancelled
from lftools.geocapt.topogeo import datetime_decimal_str, str_decimal_to_datetime
import codecs
import math
import os
from qgis.PyQt.QtGui import QIcon, QColor


class Pos2layer(QgsProcessingAlgorithm):

    LOC = QgsApplication.locale()[:2]

    def tr(self, *string):
        return translate(string, self.LOC)

    def createInstance(self):
        return Pos2layer()

    def name(self):
        return 'pos2layer'

    def displayName(self):
        return self.tr('POS file (.pos) to layer', 'POS para camada')

    def group(self):
        return self.tr('GNSS', 'GNSS')

    def groupId(self):
        return 'gnss'

    def tags(self):
        return 'GeoOne,gps,position,ibge,.pos,rtklib,ppp,navigation,vemos,satellites,rinex,surveying,glonass,beidou,compass,galileu,track,kinematic,rtk,ntrip,static'.split(',')

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'images/satellite.png'))

    txt_en = '''Loads a GNSS POS file (.pos) as a point layer.
Compatibility: RTKLIB and IBGE-PPP.
Types:
◼️ All processed points
◼️ Last point
For relative positioning (RTK/PPK), base station standard deviations may be used to propagate rover coordinate precisions.'''

    txt_pt = '''Carrega um arquivo POS (.pos) de processamento GNSS como camada de pontos.
Compatibilidade: RTKLIB e IBGE-PPP.
Tipos:
◼️ Todos os pontos processados
◼️ Último ponto

Para posicionamento relativo (RTK/PPK), os desvios-padrão da estação base podem ser usados para propagar as precisões das coordenadas do rover.'''

    figure = 'images/tutorial/gnss_pos2layer.jpg'

    def shortHelpString(self):
        social_BW = Imgs().social_BW
        footer = '''<div align="center">
                      <img src="'''+ os.path.join(os.path.dirname(os.path.dirname(__file__)), self.figure) +'''">
                      </div>
                      <div align="left">
                      <p>
                      <b><a href="'''+ self.tr('https://portal.geoone.com.br/m/lessons/pvgnss?classId=3644') + '''" target="_blank">'''+ self.tr('Click here to watch a full class on this tool',
                                    'Clique aqui para assistir uma aula completa sobre esta ferramenta') +'''</a></b>
                      </p>
                      <p>
                      <b><a href="'''+ self.tr('https://geoone.com.br/pvgnss/') + '''" target="_blank">'''+ self.tr('Sign up for the GNSS with RTKLib and QGIS course',
                                    'Inscreva-se no curso de GNSS com RTKLib e QGIS') +'</a><br><br>'+ self.tr('Author: Leandro Franca', 'Autor: Leandro França')+'''</b>
                      </p>'''+ social_BW + '''
                    </div>'''
        return self.tr(self.txt_en, self.txt_pt) + self.tr('<br><br>Use ellipsoidal heights. Enter antenna height only if still included. The CRS labels the input unless an explicit frame conversion is selected. For IGS20 or IGc20 select the source only after checking the orbit product. VEMOS shifts horizontal coordinates to 2000.4 using bilinear interpolation or the nearest node. Z remains ellipsoidal. h_normal uses hgeoHNOR and h_geoid uses EGM or MAPGEO. Outside the grid the derived height is NULL.', '<br><br>Use altitudes geométricas. Desconte a antena apenas se ainda não foi descontada. O SRC identifica as coordenadas de entrada, salvo conversão explícita. Confira o referencial das órbitas no relatório JSON antes de selecionar IGS20 ou IGc20.<br><br>VEMOS reduz a posição horizontal para 2000,4 por interpolação bilinear ou pelo nó mais próximo. Não aplique duas vezes. O Z mantém a altitude geométrica. A grade instalada fornece a altitude normal (h_normal, hgeoHNOR) ou referida ao geoide (h_geoid, EGM ou MAPGEO). Fora da grade, a altitude derivada fica nula.') + footer


    FILE = 'FILE'
    TYPE = 'TYPE'
    HEIGHT = 'HEIGHT'
    OUTPUT = 'OUTPUT'
    CRS = 'CRS'
    VEMOS = 'VEMOS'
    SIGMA_X_BASE = 'SIGMA_X_BASE'
    SIGMA_Y_BASE = 'SIGMA_Y_BASE'
    SIGMA_Z_BASE = 'SIGMA_Z_BASE'

    def initAlgorithm(self, config=None):

        self.addParameter(
            QgsProcessingParameterFile(
                self.FILE,
                self.tr('POS file (.pos)', 'Arquivo POS (.pos)'),
                behavior = Qgis.ProcessingFileParameterBehavior.File,
                fileFilter = 'POS (*.pos)'
            )
        )

        tipo = [self.tr('All points processed','Todos os pontos processados'),
                self.tr('Last point','Último ponto')
               ]

        self.addParameter(
            QgsProcessingParameterEnum(
                self.TYPE,
                self.tr('Type', 'Tipo'),
                options = tipo,
                defaultValue = 0
            )
        )

        self.addParameter(
            QgsProcessingParameterNumber(
                self.HEIGHT,
                self.tr('Antenna height', 'Altura da antena'),
                type = QgsProcessingParameterNumber.Type.Double,
                defaultValue = 0.0,
                minValue = 0
                )
            )

        self.addParameter(
            QgsProcessingParameterCrs(
                self.CRS,
                self.tr('CRS', 'SRC'),
                QgsCoordinateReferenceSystem('EPSG:4674' if self.LOC == 'pt' else 'EPSG:4326')
                )
            )

        vemos = [self.tr('None', 'Nenhum'),
                self.tr('VEMOS2009'),
                self.tr('VEMOS2017'),
                self.tr('VEMOS2022')
                ]

        self.addParameter(
            QgsProcessingParameterEnum(
                self.VEMOS,
                self.tr('Velocity Model', 'Modelo de Velocidade'),
                options = vemos,
                defaultValue= 0
            )
        )

        self.addParameter(QgsProcessingParameterEnum(
            'SOURCE_FRAME', self.tr('Frame conversion to SIRGAS2000', 'Conversão de referencial para SIRGAS2000'),
            options=[self.tr('None', 'Nenhum'), 'IGS20 → SIRGAS2000', 'IGc20 → SIRGAS2000'], defaultValue=0))
        self.models = available(ResourceManager(QgsApplication.qgisSettingsDirPath()))
        vertical = QgsProcessingParameterEnum(
            'VERTICAL', self.tr('Installed height model', 'Modelo altimétrico instalado'),
            options=['—', *self.models], defaultValue='—')
        vertical.setUsesStaticStrings(True)
        self.addParameter(vertical)

        # Parametros para sigma da base
        self.addParameter(
            QgsProcessingParameterNumber(
                self.SIGMA_X_BASE,
                self.tr('Base Sigma X (m) - East', 'Sigma Base X (m) - Este'),
                type = QgsProcessingParameterNumber.Type.Double,
                defaultValue = 0,
                minValue = 0.0,
                optional = True
            )
        )

        self.addParameter(
            QgsProcessingParameterNumber(
                self.SIGMA_Y_BASE,
                self.tr('Base Sigma Y (m) - North', 'Sigma Base Y (m) - Norte'),
                type = QgsProcessingParameterNumber.Type.Double,
                defaultValue = 0,
                minValue = 0.0,
                optional = True
            )
        )

        self.addParameter(
            QgsProcessingParameterNumber(
                self.SIGMA_Z_BASE,
                self.tr('Base Sigma Z (m) - Up', 'Sigma Base Z (m) - Altura'),
                type = QgsProcessingParameterNumber.Type.Double,
                defaultValue = 0,
                minValue = 0.0,
                optional = True
            )
        )


        self.addParameter(
            QgsProcessingParameterFeatureSink(
                self.OUTPUT,
                self.tr('Point layer', 'Camada de ponto(s)')
            )
        )


    def processAlgorithm(self, parameters, context, feedback):

        caminho = self.parameterAsFile(
            parameters,
            self.FILE,
            context
        )
        if not caminho:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.FILE))

        path, file = os.path.split(caminho)
        nome = file

        aa = self.parameterAsDouble(
            parameters,
            self.HEIGHT,
            context
        )

        crs = self.parameterAsCrs(
            parameters,
            self.CRS,
            context
        )
        if not crs.isGeographic():
            raise QgsProcessingException(self.tr('Choose a geographic CRS!', 'Escolha um SRC geográfico!'))

        model_vel = self.parameterAsEnum(
            parameters,
            self.VEMOS,
            context
        )

        sigma_x_base = self.parameterAsDouble(parameters, self.SIGMA_X_BASE, context)
        sigma_y_base = self.parameterAsDouble(parameters, self.SIGMA_Y_BASE, context)
        sigma_z_base = self.parameterAsDouble(parameters, self.SIGMA_Z_BASE, context)

        sigma_x_base = 0.0 if sigma_x_base is None else sigma_x_base
        sigma_y_base = 0.0 if sigma_y_base is None else sigma_y_base
        sigma_z_base = 0.0 if sigma_z_base is None else sigma_z_base

        itens  = {"ord": QMetaType.Type.Int,
                  "lat": QMetaType.Type.Double,
                  "lon": QMetaType.Type.Double,
                  "h": QMetaType.Type.Double,
                  self.tr("datetime","datahora"): QMetaType.Type.QString,
                  "sigma_x": QMetaType.Type.Double,
                  "sigma_y": QMetaType.Type.Double,
                  "sigma_z": QMetaType.Type.Double,
                  "num_sat": QMetaType.Type.Int,
                  "quality": QMetaType.Type.QString,
                  "h_reduction": QMetaType.Type.Double,
             }
        source = (None, 'IGS20', 'IGc20')[self.parameterAsEnum(parameters, 'SOURCE_FRAME', context)]
        model = (None, 'VEMOS2009', 'VEMOS2017', 'VEMOS2022')[model_vel]
        vertical = self.parameterAsString(parameters, 'VERTICAL', context)
        vertical = None if vertical in ('', '—') else vertical
        if (source or model or (vertical and not vertical.startswith('EGM'))) and crs.authid() not in ('EPSG:4674', 'EPSG:4989'):
            raise QgsProcessingException(self.tr('Select SIRGAS2000 for these corrections.', 'Selecione SIRGAS2000 para estas correções.'))
        grids = []
        if vertical:
            manager = ResourceManager(QgsApplication.qgisSettingsDirPath(), feedback.isCanceled)
            try:
                paths = manager.locate(self.models[vertical])
                if not paths:
                    raise ValueError(vertical)
                grids = [Grid(path) for path in paths]
            except Cancelled:
                return {}
            except (KeyError, OSError, ValueError, RuntimeError) as error:
                raise QgsProcessingException(str(error)) from error

        for name in ('lat_pos lon_pos h_pos epoch_pos epoch_out vel_n vel_e dn_m de_m '
                     'offset_m h_normal h_geoid sigma_mod sd_n sd_e sd_u sdne sdeu sdun '
                     'age_s ratio gdop tzd_m dlat_m dlon_m dhgt_m').split():
            itens[name] = QMetaType.Type.Double
        for name in ('frame_in', 'vel_model', 'vel_interp', 'alt_model'):
            itens[name] = QMetaType.Type.QString
        Fields = QgsFields()
        for item in itens:
            Fields.append(QgsField(item, itens[item]))

        (sink, dest_id) = self.parameterAsSink( parameters, self.OUTPUT, context, Fields, Qgis.WkbType.PointZ, crs)
        if sink is None:
            raise QgsProcessingException(self.invalidSinkError(parameters, self.OUTPUT))

        arq = codecs.open(caminho, 'r', encoding='utf-8', errors='ignore')

        saida = self.parameterAsEnum(
            parameters,
            self.TYPE,
            context
        )
        quality_dic = {1:'1: fix', 2:'2: float', 3:'3: sbas', 4:'4: dgps', 5: '5: single', 6: '6: ppp'}

        # IBGE ou RTKLIB
        linha = arq.readline()
        arq.close()
        if linha.startswith('%'):
            tipo = 'rtklib'
            feedback.pushInfo(self.tr("It's a RTKLIB file!", 'É um arquivo do RTKLIB!'))
        elif linha.startswith('-'):
            tipo = 'ibge'
            feedback.pushInfo(self.tr("It's a IBGE-PPP file!", 'É um arquivo do PPP-IBGE!'))
        else:
            raise QgsProcessingException(self.tr('Unrecognized POS file format!', 'Formato de arquivo POS não reconhecido!'))

        arq = codecs.open(caminho, 'r', encoding='utf-8', errors='ignore')
        lista = []
        dic = {}
        if tipo == 'rtklib':
            # O RTKLIB pode exportar latitude/longitude em graus decimais
            # ou em graus, minutos e segundos (GMS/DMS). Detecta o formato
            # pelo cabecalho para interpretar corretamente as colunas.
            coord_format = None
            for linha in arq.readlines():
                if linha.startswith('%'):
                    cabecalho = linha.lower()
                    if any(marker in cabecalho for marker in ('x-ecef', 'e-baseline', 'orthometric', '/msl')):
                        coord_format = 'unsupported'
                        break
                    if 'latitude(deg)' in cabecalho and 'longitude(deg)' in cabecalho:
                        coord_format = 'decimal'
                    elif 'latitude(d' in cabecalho and 'longitude(d' in cabecalho:
                        coord_format = 'dms'
                elif linha.strip():
                    lista.append(linha.split())
            arq.close()

            # Compatibilidade com arquivos RTKLIB sem a linha de cabecalho
            # esperada: 15 campos no formato decimal e 19 no formato GMS.
            if coord_format is None and lista:
                if len(lista[0]) >= 19:
                    coord_format = 'dms'
                elif len(lista[0]) >= 15:
                    coord_format = 'decimal'

            if coord_format not in ('decimal', 'dms'):
                raise QgsProcessingException(
                    self.tr(
                        'Unsupported RTKLIB coordinate format. Export latitude/longitude as decimal degrees or DMS.',
                        'Formato de coordenadas RTKLIB nao suportado. Exporte latitude/longitude em graus decimais ou GMS.'
                    )
                )

            def dms_to_decimal(degrees, minutes, seconds):
                degrees = float(degrees)
                minutes = float(minutes)
                seconds = float(seconds)
                signal = -1.0 if math.copysign(1, degrees) < 0 else 1.0
                return degrees + signal * (minutes / 60.0 + seconds / 3600.0)

            for k,pnt in enumerate(lista):
                if coord_format == 'dms':
                    lat = dms_to_decimal(pnt[2], pnt[3], pnt[4])
                    lon = dms_to_decimal(pnt[5], pnt[6], pnt[7])
                    h = float(pnt[8])
                    q_idx = 9
                else:
                    lat = float(pnt[2])
                    lon = float(pnt[3])
                    h = float(pnt[4])
                    q_idx = 5

                ano, mes, dia = pnt[0].split('/')
                hora, minuto, segundo = pnt[1].split(':')
                datahora = datetime_decimal_str(int(ano), int(mes), int(dia), int(hora), int(minuto), float(segundo))

                quality_code = int(pnt[q_idx])
                quality = quality_dic.get(quality_code, str(quality_code))
                nsat = int(pnt[q_idx + 1])
                slat = float(pnt[q_idx + 2])
                slon = float(pnt[q_idx + 3])
                sh = float(pnt[q_idx + 4])

                # Calcula sigmas propagados
                sigma_x_prop = math.sqrt(slon**2 + sigma_x_base**2)
                sigma_y_prop = math.sqrt(slat**2 + sigma_y_base**2)
                sigma_z_prop = math.sqrt(sh**2 + sigma_z_base**2)

                dic[k+1] = {'lat': lat, 'lon':lon, 'h': h, 'datahora': datahora, 'quality': quality, 'nsat': nsat,
                          'slat': sigma_y_prop, 'slon': sigma_x_prop, 'sh':sigma_z_prop,
                          'extra': dict(sd_n=slat, sd_e=slon, sd_u=sh,
                                        **dict(zip(('sdne','sdeu','sdun','age_s','ratio'),
                                                   map(float, pnt[q_idx+5:q_idx+10]))))}
        elif tipo == 'ibge':
            for linha in arq.readlines():
                if linha[0:3] == 'FWD':
                    while '  ' in linha:
                        linha = linha.replace('  ', ' ')
                    lista += [linha.split(' ')]
            arq.close()
            for k,pnt in enumerate(lista):
                lat = float(pnt[20]) + math.copysign(1, float(pnt[20]))*(float(pnt[21])/60. + float(pnt[22])/3600)
                lon = float(pnt[23]) + math.copysign(1, float(pnt[23]))*(float(pnt[24])/60. + float(pnt[25])/3600)
                h = float(pnt[26])
                ano, mes, dia = pnt[4].split('-')
                hora, minuto, segundo = pnt[5].split(':')
                if int(float(segundo)) != 60:
                    datahora = datetime_decimal_str(int(ano), int(mes), int(dia), int(hora), int(minuto), float(segundo))
                else:
                    if int(minuto) < 59:
                        datahora = datetime_decimal_str(int(ano), int(mes), int(dia), int(hora), int(minuto) + 1, 0)
                    else:
                        datahora = datetime_decimal_str(int(ano), int(mes), int(dia), int(hora) + 1, 0, 0)
                quality = 'ppp-ibge'
                nsat = int(pnt[6])
                slat = float(pnt[15])
                slon = float(pnt[16])
                sh = float(pnt[17])
                dic[k+1] = {'lat': lat, 'lon':lon, 'h': h, 'datahora': datahora, 'quality': quality, 'nsat': nsat,
                          'slat': slat, 'slon': slon, 'sh':sh, 'extra': dict(frame_in=pnt[1], sd_n=slat,
                          sd_e=slon, sd_u=sh, gdop=float(pnt[7]), tzd_m=float(pnt[14]),
                          dlat_m=float(pnt[10]), dlon_m=float(pnt[11]), dhgt_m=float(pnt[12]))}
        if not dic:
            raise QgsProcessingException(self.tr('Unrecognized POS file format!', 'Formato de arquivo POS não reconhecido!'))
        if tipo == 'ibge' and (source or (model and any(r['extra']['frame_in'] != 'SIRGAS2000' for r in dic.values()))):
            raise QgsProcessingException(self.tr('Check the frame in the IBGE POS.', 'Confira o referencial do POS do IBGE. Desative a conversão de referencial.'))
        rows = [len(dic)] if saida else dic
        outside = nearest = 0
        for k, item in enumerate(rows):
            if feedback.isCanceled():
                break
            row = dic[item]
            try:
                attrs = adjust(row['lat'], row['lon'], row['h'],
                               str_decimal_to_datetime(row['datahora']), source, model, vertical, grids)
            except ValueError as error:
                raise QgsProcessingException(self.tr('Check frame, epoch and model coverage', 'Verifique o referencial, a época e a cobertura do modelo') + ' — ' + str(error)) from error
            attrs.update(row['extra'])
            attrs.update(ord=item, sigma_x=row['slon'], sigma_y=row['slat'], sigma_z=row['sh'],
                         num_sat=row['nsat'], quality=row['quality'], h_reduction=aa)
            attrs[self.tr('datetime','datahora')] = row['datahora']
            for field in ('h', 'h_normal', 'h_geoid'):
                if field in attrs:
                    attrs[field] -= aa
            outside += int(bool(vertical) and attrs.get('offset_m') is None)
            nearest += int(attrs.get('vel_interp') == 'nearest')
            feat = QgsFeature(Fields)
            for field, value in attrs.items():
                feat[field] = value
            feat.setGeometry(QgsPoint(attrs['lon'], attrs['lat'], attrs['h']))
            if not sink.addFeature(feat, QgsFeatureSink.Flag.FastInsert):
                raise QgsProcessingException(sink.lastError())
            feedback.setProgress(int(100*(k+1)/len(rows)))
        if nearest:
            feedback.pushWarning(self.tr('VEMOS nearest node', 'VEMOS por nó mais próximo') + ' — ' + str(nearest))
        if outside:
            feedback.pushWarning(self.tr('Outside grid or NoData', 'Fora da grade ou sem dados') + ' — ' + str(outside))

        feedback.pushInfo(self.tr('Operation completed successfully!', 'Operação finalizada com sucesso!'))
        feedback.pushInfo(self.tr('Leandro Franca - Cartographic Engineer', 'Leandro França - Eng Cart'))

        global renamer
        renamer = Renamer(nome)
        context.layerToLoadOnCompletionDetails(dest_id).setPostProcessor(renamer)

        self.SAIDA = dest_id

        return {self.OUTPUT: dest_id}
    

    def postProcessAlgorithm(self, context, feedback):
        layer = QgsProcessingUtils.mapLayerFromString(self.SAIDA, context)
        if layer is not None:

           # Criar a simbologia baseada em regras
            root_rule = QgsRuleBasedRenderer.Rule(None)

            # Helper: cria regra com filtro, label e cor
            def add_rule(filter_expr, label, color_hex, size=2.1):
                rule = QgsRuleBasedRenderer.Rule(QgsSymbol.defaultSymbol(layer.geometryType()))
                rule.setFilterExpression(filter_expr)
                rule.setLabel(label)
                rule.symbol().setColor(QColor(color_hex))
                rule.symbol().setSize(size)
                root_rule.appendChild(rule)

            # FIX (verde)
            add_rule('"quality" = \'1: fix\'',   "1: fix",    "#33a02c")  # verde

            # FLOAT (laranja)
            add_rule('"quality" = \'2: float\'', "2: float",  "#FF8C00")  # laranja

            # SINGLE (vermelho)
            add_rule('"quality" = \'5: single\'',"5: single", "#FF0000")  # vermelho

            # PPP (roxo)
            add_rule('"quality" in (\'6: ppp\', \'ppp-ibge\')',   "6: ppp",    "#c45ec4")  # roxo

            # OUTROS (cinza) - pega tudo que não caiu nas regras acima
            add_rule('ELSE', self.tr('others', 'outras'), "#b0b0b0")      # cinza

            # Aplicar a simbologia baseada em regras na camada
            renderer = QgsRuleBasedRenderer(root_rule)
            layer.setRenderer(renderer)
            layer.triggerRepaint()

        return {}

class Renamer (QgsProcessingLayerPostProcessorInterface):
    def __init__(self, layer_name):
        self.name = layer_name
        super().__init__()

    def postProcessLayer(self, layer, context, feedback):
        layer.setName(self.name)


  