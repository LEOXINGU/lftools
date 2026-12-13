# -*- coding: utf-8 -*-

"""
Reamb_ImportPhotos.py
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
__date__ = '2021-02-16'
__copyright__ = '(C) 2021, Leandro França'

from qgis.PyQt.QtCore import QMetaType
from qgis.core import (QgsApplication,
                       QgsGeometry,
                       QgsPoint,
                       Qgis,
                       QgsFeature,
                       QgsField,
                       QgsFields,
                       QgsCoordinateReferenceSystem,
                       QgsProcessingParameterFile,
                       QgsProcessingParameterBoolean,
                       QgsProcessingParameterEnum,
                       QgsFeatureSink,
                       QgsProcessingUtils,
                       QgsProcessingException,
                       QgsProcessingAlgorithm,
                       QgsProcessingParameterFeatureSink)

import datetime
import shutil
from lftools.geocapt.imgs import Imgs
from lftools.geocapt.topogeo import azimute as CalAZ
from lftools.geocapt.cartography import simbologiaPontos3D
from lftools.translations.translate import translate
import os, re
import processing
from math import isfinite, pi
from struct import error as StructError
from qgis.PyQt.QtGui import QIcon


class ImportPhotos(QgsProcessingAlgorithm):

    LOC = QgsApplication.locale()[:2]

    def tr(self, *string):
        return translate(string, self.LOC)

    def createInstance(self):
        return ImportPhotos()

    def name(self):
        return 'importphotos'

    def displayName(self):
        return self.tr('Photos with geotag', 'Fotos com geotag')

    def group(self):
        return self.tr('Reambulation', 'Reambulação')

    def groupId(self):
        return 'reambulation'

    def tags(self):
        return 'GeoOne,import,photo,reambulation,geotag,geophoto,reambulação,fotografia,photography,drone,DJI'.split(',')

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'images/reamb_camera.png'))

    txt_en = 'Imports geotagged photos (JPEG, TIFF, and DNG, including drone RAW files) into a 3D point layer. Reads altitude, azimuth, and, for compatible DJI images, yaw, pitch, and roll.'
    txt_pt = 'Importa fotos georreferenciadas (JPEG, TIFF e DNG, incluindo RAW de drones) para uma camada de pontos 3D. Lê altitude, azimute e, em imagens DJI compatíveis, yaw, pitch e roll.'
    figure = 'images/tutorial/reamb_geotag.jpg'

    def shortHelpString(self):
        social_BW = Imgs().social_BW
        footer = '''<div align="center">
                      <img src="'''+ os.path.join(os.path.dirname(os.path.dirname(__file__)), self.figure) +'''">
                      </div>
                      <div align="right">
                      <p align="right">
                      <b>'''+self.tr('Author: Leandro Franca', 'Autor: Leandro França')+'''</b>
                      </p>'''+ social_BW + '''</div>
                    </div>'''
        return self.tr(self.txt_en, self.txt_pt) + footer

    FOLDER = 'FOLDER'
    NONGEO = 'NONGEO'
    OUTPUT = 'OUTPUT'
    SUBFOLDER = 'SUBFOLDER'
    AZIMUTH = 'AZIMUTH'
    YPR = 'YPR'
    STYLE = 'STYLE'

    def initAlgorithm(self, config=None):

        self.addParameter(
            QgsProcessingParameterFile(
                self.FOLDER,
                self.tr('Folder with geotagged photos', 'Pasta de fotos com Geotag'),
                behavior=Qgis.ProcessingFileParameterBehavior.Folder,
                defaultValue=None
            )
        )

        self.addParameter(
            QgsProcessingParameterBoolean(
                self.SUBFOLDER,
                self.tr('Check subfolders', 'Verificar sub-pastas'),
                defaultValue = False
            )
        )

        STYLES = [self.tr('Simple Camera', 'Camera simples'),
                  self.tr('Drone'),
                  self.tr('VR Photo 360°', 'RV Foto 360°') ]

        self.addParameter(
            QgsProcessingParameterEnum(
                self.STYLE,
                self.tr('Layer Style', 'Estilo da camada'),
                options = STYLES,
                defaultValue= 0
            )
        )

        self.addParameter(
            QgsProcessingParameterBoolean(
                self.AZIMUTH,
                self.tr('Estimate azimuth', 'Estimar azimute'),
                defaultValue = False
            )
        )

        self.addParameter(
            QgsProcessingParameterBoolean(
                self.YPR,
                self.tr('Yaw, pitch, roll'),
                defaultValue = False
            )
        )

        self.addParameter(
            QgsProcessingParameterFile(
                self.NONGEO,
                self.tr('Folder to copy the photos without geotag', 'Pasta para copiar as fotos sem geotag'),
                behavior=Qgis.ProcessingFileParameterBehavior.Folder,
                defaultValue=None,
                optional = True
            )
        )


        self.addParameter(
            QgsProcessingParameterFeatureSink(
                self.OUTPUT,
                self.tr('Geolocated photos', 'Fotos Geolocalizadas')
            )
        )


    def processAlgorithm(self, parameters, context, feedback):

        from lftools.dependencies import ensure_pillow
        Image = ensure_pillow(feedback)
        if Image is None:
            raise QgsProcessingException(
                "The Pillow library (PIL) is required for this tool and could not be loaded automatically."
            )

        from PIL import TiffTags
        from PIL.TiffImagePlugin import IFDRational, ImageFileDirectory_v2
        ImageFileDirectory_v2._load_dispatch[13] = ImageFileDirectory_v2._load_dispatch[TiffTags.LONG]

        pasta = self.parameterAsFile(
            parameters,
            self.FOLDER,
            context
        )
        if not pasta:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.FOLDER))

        subpasta = self.parameterAsBool(
            parameters,
            self.SUBFOLDER,
            context
        )

        CalcAz = self.parameterAsBool(
            parameters,
            self.AZIMUTH,
            context
        )
        if CalcAz:
            Atributos = []

        YPR = self.parameterAsBool(
            parameters,
            self.YPR,
            context
        )

        fotos_nao_geo = self.parameterAsFile(
            parameters,
            self.NONGEO,
            context
        )

        feedback.pushInfo(self.tr('Checking files in the folder...', 'Checando arquivos na pasta...'))
        lista = []
        if subpasta:
            for root, dirs, files in os.walk(pasta, topdown=True):
                for name in files:
                    if (name).lower().endswith(('.jpg', '.jpeg', '.tif', '.tiff', '.dng')):
                        lista += [os.path.join(root, name)]
        else:
            for item in os.listdir(pasta):
                if (item).lower().endswith(('.jpg', '.jpeg', '.tif', '.tiff', '.dng')):
                    lista += [os.path.join(pasta, item)]

        tam = len(lista)
        copy_ngeo = False
        if os.path.isdir(fotos_nao_geo):
            copy_ngeo = True

        def numero_gps(valor):
            if isinstance(valor, bool) or not isinstance(valor, (int, float, IFDRational)):
                raise ValueError
            if isinstance(valor, IFDRational) and valor.denominator <= 0:
                raise ValueError
            numero = float(valor)
            if not isfinite(numero):
                raise ValueError
            return numero

        # Funcao para transformar os dados do EXIF em coordenadas em graus decimais
        def coordenada(valores, ref, positiva, negativa, limite):
            if isinstance(ref, bytes):
                ref = ref.decode('ascii')
            if not isinstance(ref, str):
                raise ValueError
            ref = ref.rstrip('\x00').upper()
            if ref not in (positiva, negativa):
                raise ValueError
            if not isinstance(valores, (tuple, list)) or len(valores) != 3:
                raise ValueError
            graus, minutos, segundos = (numero_gps(valor) for valor in valores)
            if not (0 <= graus <= limite and 0 <= minutos < 60 and 0 <= segundos < 60):
                raise ValueError
            decimal = graus + minutos / 60 + segundos / 3600
            if decimal > limite or (graus == limite and (minutos or segundos)):
                raise ValueError
            return -decimal if ref == negativa else decimal

        def altitude_gps(gps):
            ref = gps.get(5, 0)
            if isinstance(ref, bytes) and len(ref) == 1:
                ref = ref[0]
            if type(ref) is not int or ref not in (0, 1):
                raise ValueError
            if 6 not in gps:
                return None
            altitude = numero_gps(gps[6])
            return -abs(altitude) if ref == 1 else altitude

        # Funcao para gerar o padrao data-hora
        def data_hora(texto):
            data_hora = texto.replace(' ',':').replace('-',':')
            data_hora = data_hora.split(':')
            ano = int(data_hora[0])
            mes = int(data_hora[1])
            dia = int(data_hora[2])
            hora = int(data_hora[3])
            minuto = int(data_hora[4])
            segundo = int(data_hora[5])
            data_hora = str(datetime.datetime(ano, mes, dia, hora, minuto, segundo))
            return data_hora
        
        # Criando Output
        crs = QgsCoordinateReferenceSystem('EPSG:4326')
        fields = QgsFields()
        fields.append(QgsField(self.tr('name'), QMetaType.Type.QString))
        fields.append(QgsField(self.tr('longitude'), QMetaType.Type.Double))
        fields.append(QgsField(self.tr('latitude'), QMetaType.Type.Double))
        fields.append(QgsField(self.tr('altitude'), QMetaType.Type.Double))
        fields.append(QgsField(self.tr('azimuth'), QMetaType.Type.Int))
        fields.append(QgsField(self.tr('date_time'), QMetaType.Type.QString))
        fields.append(QgsField(self.tr('path'), QMetaType.Type.QString))
        fields.append(QgsField(self.tr('make','fabricante'), QMetaType.Type.QString))
        fields.append(QgsField(self.tr('model','modelo'), QMetaType.Type.QString))
        if YPR:
            fields.append(QgsField(self.tr('FlightYaw'), QMetaType.Type.Double))
            fields.append(QgsField(self.tr('FlightPitch'), QMetaType.Type.Double))
            fields.append(QgsField(self.tr('FlightRoll'), QMetaType.Type.Double))
            fields.append(QgsField(self.tr('GimbalYaw'), QMetaType.Type.Double))
            fields.append(QgsField(self.tr('GimbalPitch'), QMetaType.Type.Double))
            fields.append(QgsField(self.tr('GimbalRoll'), QMetaType.Type.Double))

        (sink, dest_id) = self.parameterAsSink(
            parameters,
            self.OUTPUT,
            context,
            fields,
            Qgis.WkbType.PointZ,
            crs
        )
        if sink is None:
            raise QgsProcessingException(self.invalidSinkError(parameters, self.OUTPUT))

        Percent = 100.0/tam if tam!=0 else 0

        for index, filepath in enumerate(lista):
            arquivo = os.path.basename(filepath)
            jpeg = filepath.lower().endswith(('.jpg', '.jpeg'))
            try:
                with Image.open(filepath) as img:
                    # JPEG inclui os campos do sub-IFD EXIF no retorno de _getexif().
                    if img.format == 'JPEG':
                        exif = img._getexif() or {}
                        gps = exif.get(34853, {})
                    else:
                        exif = img.getexif()
                        gps = exif.get_ifd(34853)
                    if not isinstance(gps, dict):
                        raise ValueError
                    lat = coordenada(gps[2], gps[1], 'N', 'S', 90)
                    lon = coordenada(gps[4], gps[3], 'E', 'W', 180)
                    altitude = altitude_gps(gps)
                    data = exif.get(36867, exif.get(306))
                    fabricante = str(exif.get(271, '')).replace('\x00', '')
                    modelo = str(exif.get(272, '')).replace('\x00', '')
            except (OSError, EOFError, Image.DecompressionBombError, SyntaxError, StructError,
                    KeyError, IndexError, TypeError, ValueError, OverflowError, ZeroDivisionError):
                feedback.reportError(self.tr(
                    'The file "{}" has missing, invalid or unreadable GPS metadata.',
                    'A imagem "{}" tem metadados GPS ausentes, inv?lidos ou ileg?veis.'
                ).format(arquivo))
                if copy_ngeo:
                    try:
                        shutil.copy2(filepath, os.path.join(fotos_nao_geo, arquivo))
                    except OSError:
                        feedback.reportError(self.tr(
                            'Could not copy the file "{}".',
                            'N?o foi poss?vel copiar a imagem "{}".'
                        ).format(arquivo))
            else:
                Az = None
                date_time = None
                metadados_invalidos = False
                if jpeg and 17 in gps:
                    try:
                        Az = numero_gps(gps[17])
                    except (ValueError, OverflowError):
                        metadados_invalidos = True
                if data is not None:
                    try:
                        date_time = data_hora(data)
                    except (AttributeError, IndexError, TypeError, ValueError, OverflowError):
                        metadados_invalidos = True
                if metadados_invalidos:
                    feedback.reportError(self.tr(
                        'The file "{}" has invalid date or azimuth metadata.',
                        'A imagem "{}" tem metadados de data ou azimute inv?lidos.'
                    ).format(arquivo))

                att = [arquivo, lon, lat, altitude, Az, date_time, filepath, fabricante, modelo]
                if YPR:
                    orientacao = self.extract_dji_orientation(filepath)
                    if jpeg and not CalcAz:
                        att[4] = orientacao[0]
                    att.extend(orientacao)
                if CalcAz:
                    Atributos.append(att)
                else:
                    feature = QgsFeature(fields)
                    feature.setGeometry(QgsGeometry(QgsPoint(lon, lat, altitude if altitude is not None else 0)))
                    feature.setAttributes(att)
                    sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)
            if feedback.isCanceled():
                break
            feedback.setProgress(int((index+1) * Percent))


        if CalcAz and len(Atributos) > 0:
            # Calcular azimutes
            ultimo_azimute = None
            for k in range(len(Atributos)-1):
                pntA = QgsPoint(float(Atributos[k][1]), float(Atributos[k][2]))
                pntB = QgsPoint(float(Atributos[k+1][1]), float(Atributos[k+1][2]))
                angulo = CalAZ(pntA, pntB)[0]
                if angulo is not None:
                    ultimo_azimute = int(180*angulo/pi)
                    Atributos[k][4] = ultimo_azimute
            if ultimo_azimute is not None:
                Atributos[-1][4] = ultimo_azimute

            # Criar feições
            for att in Atributos:
                feature = QgsFeature(fields)
                lon, lat = att[1], att[2]
                h = att[3] if att[3] is not None else 0
                feature.setGeometry(QgsGeometry(QgsPoint(float(lon), float(lat), float(h))))
                feature.setAttributes(att)
                sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)

        feedback.pushInfo(self.tr('Operation completed successfully!', 'Operação finalizada com sucesso!'))
        feedback.pushInfo(self.tr('Leandro Franca - Cartographic Engineer', 'Leandro França - Eng Cart'))

        estilo = self.parameterAsEnum(
            parameters,
            self.STYLE,
            context
        )
        self.ESTILO = [4,1,2][estilo]  # 0:camera simples (4), 1:drone (1), 2:camera 360 (2)
        self.SAIDA = dest_id
        self.pasta = pasta
        return {self.OUTPUT: dest_id}
    
    
    def extract_dji_orientation(self, image_path):
        """
        Extrai yaw, pitch e roll de imagens DJI (JPEG, DNG, etc.) analisando o bloco XMP embutido.
        """
        try:
            # Lê o conteúdo binário e tenta localizar o bloco XMP
            with open(image_path, "rb") as fb:
                data = fb.read()
            m = re.search(br"<x:xmpmeta[\s\S]*?</x:xmpmeta>", data, re.IGNORECASE)
            if not m:
                m = re.search(br"<xmpmeta[\s\S]*?</xmpmeta>", data, re.IGNORECASE)
            if not m:
                return None, None, None, None, None, None
            xmp = m.group(0).decode("utf-8", errors="ignore")
            # print(xmp)
            def find_attr_or_elem(names):
                """Busca valor numérico para qualquer nome de tag (atributo ou elemento)."""
                for name in names:
                    # Tenta achar como atributo
                    rx_attr = re.compile(rf'{re.escape(name)}\s*=\s*"([\-+]?\d+(?:\.\d+)?)"', re.IGNORECASE)
                    m = rx_attr.search(xmp)
                    if m:
                        return float(m.group(1))
                    # Tenta achar como elemento
                    rx_elem = re.compile(
                        rf'<[^:>]*:{re.escape(name)}\s*>([\-+]?\d+(?:\.\d+)?)\s*</[^:>]*:{re.escape(name)}\s*>',
                        re.IGNORECASE
                    )
                    m = rx_elem.search(xmp)
                    if m:
                        return float(m.group(1))
                return None

            FlightYawDegree = find_attr_or_elem(["FlightYawDegree"])
            FlightPitchDegree = find_attr_or_elem(["FlightPitchDegree"])
            FlightRollDegree = find_attr_or_elem(["FlightRollDegree"])
            
            GimbalYawDegree = find_attr_or_elem(["GimbalYawDegree"]) # "PoseYawDegrees"
            GimbalPitchDegree = find_attr_or_elem(["GimbalPitchDegree"]) # "PosePitchDegrees", 
            GimbalRollDegree = find_attr_or_elem(["GimbalRollDegree"]) # "PoseRollDegrees"

            return FlightYawDegree, FlightPitchDegree, FlightRollDegree, GimbalYawDegree, GimbalPitchDegree, GimbalRollDegree

        except (OSError, ValueError):
            return None, None, None, None, None, None
        

    def postProcessAlgorithm(self, context, feedback):
        layer = QgsProcessingUtils.mapLayerFromString(self.SAIDA, context)
        
        params = { 'LAYER' : layer, 'STYLE_POINT' : self.ESTILO, 'STYLE_LINE' : 0, 'STYLE_POLYGON' : 0 }
        processing.run("lftools:magicstyles", params)

        if self.pasta[0:2] in (r'\\', r'//'):
            layer.setMapTipTemplate(r'''[%''' + self.tr("name") + '''%]<br><img src="file://[%''' + self.tr('path') + '''%]" width="450">''')
        else:
            layer.setMapTipTemplate(r'''[%''' + self.tr("name") + '''%]<br><img src="file:///[%''' + self.tr('path') + '''%]" width="450">''')

        renderer3d = simbologiaPontos3D()
        layer.setRenderer3D(renderer3d)
        layer.trigger3DUpdate()
        layer.triggerRepaint() 

        return {self.OUTPUT: self.SAIDA}
