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
                       QgsDistanceArea,
                       QgsExpression,
                       QgsPointXY,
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

from collections import Counter, defaultdict
from datetime import datetime
from itertools import count
import shutil
from lftools.geocapt.imgs import Imgs
from lftools.geocapt import photo_metadata as pm
from lftools.geocapt.cartography import simbologiaPontos3D
from lftools.translations.translate import translate
import os
import re
import processing
from math import degrees, isfinite, pi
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

    txt_en = 'Imports geotagged photos (JPEG, TIFF and DNG) into a 3D point layer. Uses EXIF or XMP coordinates and can include drone and camera orientation, field of view (FOV), exposure and RTK positioning information. Optionally estimates azimuth from the trajectory.'
    txt_pt = 'Importa fotos georreferenciadas (JPEG, TIFF e DNG) para uma camada de pontos 3D. Usa coordenadas EXIF ou XMP e pode incluir orientação do drone e da câmera, campo de visão (FOV), exposição e informações de posicionamento RTK. Opcionalmente, estima o azimute pela trajetória.'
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
        credit = self.tr("Contribution: Prof. Ilton Marcos",
                         "Contribuição: Prof. Ilton Marcos")
        return '<p>' + self.tr(self.txt_en, self.txt_pt) + '</p><p>' + credit + '</p>' + footer

    FOLDER = 'FOLDER'
    NONGEO = 'NONGEO'
    OUTPUT = 'OUTPUT'
    SUBFOLDER = 'SUBFOLDER'
    AZIMUTH = 'AZIMUTH'
    YPR = 'YPR'
    STYLE = 'STYLE'
    CAMERA = 'CAMERA'
    EXPOSURE = 'EXPOSURE'
    POSITION = 'POSITION'

    EXTRA_FIELDS = (
        (YPR, tuple((name.removesuffix('Degree'), QMetaType.Type.Double) for name in pm.ORIENTATION)),
        (CAMERA, tuple((name, QMetaType.Type.Int if name in ('img_width', 'img_height') else QMetaType.Type.Double)
                       for name in ('focal_mm', 'focal_35mm', 'sensor_w', 'sensor_h', 'img_width',
                                    'img_height', 'fov_h', 'fov_v', 'fov_d'))),
        (EXPOSURE, (('iso', QMetaType.Type.Int), ('f_number', QMetaType.Type.Double),
                    ('exposure_s', QMetaType.Type.Double), ('exp_ev', QMetaType.Type.Double))),
        (POSITION, (
            ('alt_abs', QMetaType.Type.Double), ('alt_rel', QMetaType.Type.Double),
            ('gps_src', QMetaType.Type.QString), ('alt_src', QMetaType.Type.QString),
            ('alt_ref', QMetaType.Type.QString), ('rtk_flag', QMetaType.Type.Int),
            ('rtk_std_x', QMetaType.Type.Double), ('rtk_std_y', QMetaType.Type.Double),
            ('rtk_std_z', QMetaType.Type.Double), ('az_source', QMetaType.Type.QString),
            ('az_ref', QMetaType.Type.QString),
        )),
    )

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
                self.tr('Estimate azimuth from trajectory when unavailable', 'Estimar azimute pela trajetória quando indisponível'),
                defaultValue = False
            )
        )

        self.addParameter(
            QgsProcessingParameterBoolean(
                self.YPR,
                self.tr('Aircraft and camera orientation (yaw, pitch and roll)', 'Orientação da aeronave e da câmera (yaw, pitch e roll)'),
                defaultValue = False
            )
        )

        for key, label in (
            (self.CAMERA, self.tr('Camera parameters and field of view (FOV)', 'Parâmetros da câmera e campo de visão (FOV)')),
            (self.EXPOSURE, self.tr('Photographic exposure parameters', 'Parâmetros de exposição fotográfica')),
            (self.POSITION, self.tr('Additional positioning metadata', 'Metadados complementares de posicionamento')),
        ):
            self.addParameter(QgsProcessingParameterBoolean(key, label, defaultValue=False))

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
            raise QgsProcessingException(self.tr(
                'The Pillow library is required and could not be loaded.',
                'A biblioteca Pillow é necessária e não pôde ser carregada.'))

        folder = self.parameterAsFile(parameters, self.FOLDER, context)
        if not os.path.isdir(folder):
            raise QgsProcessingException(self.invalidSourceError(parameters, self.FOLDER))
        recursive = self.parameterAsBool(parameters, self.SUBFOLDER, context)
        estimate = self.parameterAsBool(parameters, self.AZIMUTH, context)
        groups = [(option, columns) for option, columns in self.EXTRA_FIELDS
                  if self.parameterAsBool(parameters, option, context)]
        enabled = {option for option, _ in groups}
        style = self.parameterAsEnum(parameters, self.STYLE, context)
        use_flight_yaw = style == 1 and self.YPR in enabled
        azimuth_type = QMetaType.Type.Double if use_flight_yaw else QMetaType.Type.Int
        copy_folder = self.parameterAsFile(parameters, self.NONGEO, context)
        copy_root = os.path.realpath(copy_folder) if os.path.isdir(copy_folder) else None

        feedback.pushInfo(self.tr('Checking files in the folder...', 'Checando arquivos na pasta...'))
        extensions = ('.jpg', '.jpeg', '.tif', '.tiff', '.dng')
        files = []
        for root, dirs, names in os.walk(folder):
            if feedback.isCanceled():
                break
            if copy_root and copy_root != os.path.realpath(folder):
                dirs[:] = [name for name in dirs if os.path.realpath(os.path.join(root, name)) != copy_root]
            files.extend(os.path.abspath(os.path.join(root, name))
                         for name in sorted(names) if name.lower().endswith(extensions))
            dirs.sort()
            if not recursive:
                break

        crs = QgsCoordinateReferenceSystem('EPSG:4326')
        fields = QgsFields()
        for name, kind in (
            (self.tr('name'), QMetaType.Type.QString), (self.tr('longitude'), QMetaType.Type.Double),
            (self.tr('latitude'), QMetaType.Type.Double), (self.tr('altitude'), QMetaType.Type.Double),
            (self.tr('azimuth'), azimuth_type), (self.tr('date_time'), QMetaType.Type.QString),
            (self.tr('path'), QMetaType.Type.QString),
            (self.tr('make', 'fabricante'), QMetaType.Type.QString),
            (self.tr('model', 'modelo'), QMetaType.Type.QString),
        ):
            fields.append(QgsField(name, kind))
        for option, columns in groups:
            for name, kind in columns:
                fields.append(QgsField(self.tr(name) if option == self.YPR else name, kind))

        sink, dest_id = self.parameterAsSink(parameters, self.OUTPUT, context, fields, Qgis.WkbType.PointZ, crs)
        if sink is None:
            raise QgsProcessingException(self.invalidSinkError(parameters, self.OUTPUT))
        # O driver Shapefile recusa coordenadas não finitas.
        shapefile = str(dest_id).partition('|')[0].lower().endswith('.shp')
        counts = Counter()
        queued = []

        def insert(photo, extra):
            att, _, _, az_source, az_ref = photo
            height = att[3]
            if height is None:
                height = 0.0 if shapefile else float('nan')
            feature = QgsFeature(fields)
            feature.setGeometry(QgsGeometry(QgsPoint(att[1], att[2], height, wkbType=Qgis.WkbType.PointZ)))
            values = att.copy()
            for option, _ in groups:
                values.extend(extra[option])
                if option == self.POSITION:
                    values.extend((az_source, az_ref))
            feature.setAttributes(values)
            if sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert):
                counts['imported'] += 1
                counts[extra['gps_src']] += 1
                counts['no_alt'] += att[3] is None
                for key in ('ypr', 'camera', 'exposure', 'rtk'):
                    counts[key] += extra['present'][key]
            else:
                counts['insert_errors'] += 1
                feedback.reportError(self.tr('Could not insert the photo "{}".',
                                             'Não foi possível inserir a foto "{}".').format(att[0]))

        for index, filepath in enumerate(files):
            if feedback.isCanceled():
                break
            counts['processed'] += 1
            filename = os.path.basename(filepath)
            unreadable = False
            photo = extra = None
            try:
                with Image.open(filepath) as img:
                    if img.format not in ('JPEG', 'MPO', 'TIFF'):
                        raise ValueError
                    photo, extra = self.read_photo(img, filepath, enabled, estimate, use_flight_yaw)
            except pm.METADATA_ERRORS + (Image.DecompressionBombError,):
                unreadable = True

            if photo is None:
                if unreadable:
                    counts['unreadable'] += 1
                    message = self.tr('The image "{}" is unreadable or corrupt.',
                                      'A imagem "{}" está ilegível ou corrompida.')
                else:
                    counts['no_gps'] += 1
                    message = self.tr('The photo "{}" has no valid geotag.',
                                      'A foto "{}" não possui geotag válida.')
                feedback.reportError(message.format(filename))
                if copy_root:
                    try:
                        counts['copied'] += self.copy_photo(filepath, folder, copy_root)
                    except (OSError, ValueError):
                        counts['copy_errors'] += 1
                        feedback.reportError(self.tr('Could not copy the file "{}".',
                                                     'Não foi possível copiar a imagem "{}".').format(filename))
            elif estimate:
                queued.append((photo, extra))
            else:
                insert(photo, extra)
            feedback.setProgress((80 if estimate else 100) * (index + 1) / len(files))

        if queued and not feedback.isCanceled():
            self.estimate_azimuths(queued, crs, context, feedback)
            for index, (photo, extra) in enumerate(queued):
                if feedback.isCanceled():
                    break
                insert(photo, extra)
                feedback.setProgress(80 + 20 * (index + 1) / len(queued))
        sink.finalize()

        if shapefile and counts['no_alt']:
            feedback.pushWarning(self.tr(
                'Shapefile requires a finite Z. For photos with NULL altitude, Z=0 is a storage placeholder.',
                'Shapefile exige Z finito. Nas fotos com altitude NULL, Z=0 é um valor de armazenamento.'))
        self.report_summary(feedback, len(files), counts, enabled)
        if feedback.isCanceled():
            feedback.pushInfo(self.tr('Photo import canceled.', 'Importação de fotos cancelada.'))
        else:
            feedback.setProgress(100)
            feedback.pushInfo(self.tr('Photo import finished.', 'Importação de fotos finalizada.'))
        feedback.pushInfo(self.tr('Leandro Franca - Cartographic Engineer', 'Leandro França - Eng Cart'))

        self.ESTILO = [4, 1, 2][style]
        self.SAIDA = dest_id
        return {self.OUTPUT: dest_id}

    def read_photo(self, img, filepath, enabled, estimate, use_flight_yaw=False):
        try:
            exif = img.getexif()
        except pm.METADATA_ERRORS:
            exif = None
        gps = pm.exif_ifd(exif, 34853) if exif is not None else {}
        extra_exif = pm.exif_ifd(exif, 34665) if exif is not None else {}
        exif = exif if exif is not None else {}

        def tag(key):
            return pm.exif_get(extra_exif, key, pm.exif_get(exif, key))

        coordinates = pm.exif_coordinates(gps, allow_legacy_jpeg_ref=img.format in ('JPEG', 'MPO'))
        gps_src = 'EXIF' if coordinates is not None else 'XMP'
        altitude, alt_ref = pm.exif_altitude(gps, tag(36864))
        alt_src = 'EXIF' if altitude is not None else None

        azimuth = pm.exif_number(pm.exif_get(gps, 17))
        direction_ref = pm.exif_get(gps, 16)
        direction = pm.text_value(direction_ref).upper()
        if (azimuth is not None and
                (not 0 <= azimuth < 360 or (direction_ref is not None and direction not in ('T', 'M')))):
            azimuth = None
        az_source = 'EXIF' if azimuth is not None else None
        az_ref = ({'T': 'TRUE', 'M': 'MAGNETIC'}.get(direction, 'UNKNOWN')
                  if azimuth is not None else None)
        xmp = {}
        if coordinates is None or altitude is None or enabled & {self.POSITION, self.YPR}:
            xmp = pm.extract_xmp_metadata(img, filepath)
        if coordinates is None:
            coordinates = pm.xmp_coordinates(xmp)
            if coordinates is None:
                return None, None

        def dji_number(name):
            return pm.xmp_number(pm.xmp_text(xmp, name))

        orientation = tuple(map(dji_number, pm.ORIENTATION))
        flight_yaw = orientation[0]
        has_flight_yaw = use_flight_yaw and flight_yaw is not None and -360 <= flight_yaw <= 360
        if has_flight_yaw:
            azimuth, az_source, az_ref = flight_yaw, 'FLIGHT', 'TRUE'
        elif azimuth is None and self.YPR in enabled:
            # Os campos DJI documentados são ângulos de yaw em relação ao referencial NED.
            for value, source in ((orientation[3], 'GIMBAL'), (orientation[0], 'FLIGHT')):
                if value is not None and -360 <= value <= 360:
                    azimuth, az_source, az_ref = value, source, 'TRUE'
                    break
        if azimuth is not None and not has_flight_yaw:
            azimuth = round(azimuth) % 360

        alt_abs = dji_number('AbsoluteAltitude')
        alt_rel = dji_number('RelativeAltitude')
        if altitude is None and alt_abs is not None:
            altitude, alt_src = alt_abs, 'XMP'
            status = pm.xmp_text(xmp, 'GpsStatus').upper()
            alt_ref = 'WGS84_ELLIPSOID' if status == 'RTK' else 'UNKNOWN'

        date = pm.photo_date(tag)
        serial = pm.text_value(tag(42033)) or pm.xmp_text(xmp, 'CameraSerialNumber')
        make, model = pm.text_value(tag(271)), pm.text_value(tag(272))
        values = [os.path.basename(filepath), *coordinates, altitude, azimuth,
                  date.isoformat(sep=' ') if date else None, filepath, make, model]

        camera = exposure = rtk = ()
        if self.YPR in enabled and all(angle is None for angle in orientation[3:]):
            # PIX4D reports camera attitude in its own convention.
            orientation = orientation[:3] + pm.pix4d_camera_orientation(xmp)
        extra = {self.YPR: orientation, 'gps_src': gps_src}
        if self.CAMERA in enabled:
            raw = filepath.lower().endswith('.dng') or pm.exif_get(exif, 50706) is not None
            camera = pm.camera_values(img, exif, tag, raw)
            extra[self.CAMERA] = camera
        if self.EXPOSURE in enabled:
            exposure = pm.exposure_values(tag)
            extra[self.EXPOSURE] = exposure
        if self.POSITION in enabled:
            # Preserva os desvios da DJI nas unidades originais do fabricante.
            rtk = (pm.integer(dji_number('RtkFlag')), *(
                v if v is not None and v >= 0 else None
                for v in map(dji_number, ('RtkStdLon', 'RtkStdLat', 'RtkStdHgt'))
            ))
            extra[self.POSITION] = (alt_abs, alt_rel, gps_src, alt_src, alt_ref, *rtk)
        extra['present'] = {
            'ypr': self.YPR in enabled and any(value is not None for value in orientation[3:]),
            'camera': any(value is not None for value in camera[:4]),
            'exposure': any(value is not None for value in exposure),
            'rtk': any(value is not None for value in rtk),
        }
        return [values, date if estimate else None, serial if estimate else '', az_source, az_ref], extra

    @staticmethod
    def estimate_azimuths(photos, crs, context, feedback):
        sequences = defaultdict(list)
        for photo, _ in photos:
            if feedback.isCanceled():
                return
            values, date, serial, _, _ = photo
            filename = os.path.splitext(values[0])[0]
            match = re.fullmatch(r'(.*?)([0-9]{1,12})([_-][A-Za-z][A-Za-z0-9]*)?', filename)
            prefix, number = '', None
            if match:
                # Nomes DJI podem incluir data/hora antes do contador e
                # uma letra que diferencia o sensor depois do contador.
                prefix = re.sub(r'^DJI_[0-9]{14}_$', 'DJI_', match[1], flags=re.IGNORECASE)
                prefix = (prefix + (match[3] or '')).casefold()
                number = int(match[2])
            # Sem série da câmera, exige fabricante, modelo, prefixo, data
            # e numeração consecutiva para inferir a mesma sequência.
            if not serial and not (values[7] and values[8] and prefix and date):
                continue
            if date is None and (not prefix or number is None):
                continue
            key = (os.path.dirname(values[6]), values[7], values[8], serial, prefix,
                   date.date() if date else None, bool(date and date.tzinfo))
            key_order = pm.utc_order(date) if date else number
            sequences[key].append((key_order, number, photo))

        distance = QgsDistanceArea()
        distance.setSourceCrs(crs, context.transformContext())
        distance.setEllipsoid('WGS84')

        def apply(photo, angle):
            photo[0][4] = round(degrees(angle)) % 360
            photo[3:] = ['CALCULATED', 'TRUE']

        for sequence in sequences.values():
            if feedback.isCanceled():
                return
            sequence.sort(key=lambda item: item[0])
            repeated = Counter(item[0] for item in sequence)
            last = None
            for (a, a_index, first), (b, b_index, second) in zip(sequence, sequence[1:]):
                if feedback.isCanceled():
                    return
                if repeated[a] > 1 or repeated[b] > 1:
                    continue
                if isinstance(a, datetime):
                    if (b - a).total_seconds() > 120:
                        continue
                    if None not in (a_index, b_index) and abs(b_index - a_index) != 1:
                        continue
                elif b_index != a_index + 1:
                    continue
                start = QgsPointXY(*first[0][1:3])
                end = QgsPointXY(*second[0][1:3])
                if start == end or distance.measureLine(start, end) == 0:
                    continue
                angle = distance.bearing(start, end)
                if not isfinite(angle):
                    continue
                if first[0][4] is None:
                    apply(first, angle)
                last = start, end, second
            if last and last[2] is sequence[-1][2] and last[2][0][4] is None:
                # Continuação do segmento imediatamente anterior, no ponto final.
                angle = distance.bearing(last[1], last[0]) + pi
                if isfinite(angle):
                    apply(last[2], angle)

    @staticmethod
    def copy_photo(filepath, folder, destination):
        relative = os.path.relpath(filepath, folder)
        target = os.path.join(destination, relative)
        directory = os.path.realpath(os.path.dirname(target))
        if os.path.commonpath((directory, destination)) != destination:
            raise OSError('Invalid copy destination')
        if os.path.realpath(filepath) == os.path.realpath(target):
            return False
        os.makedirs(directory, exist_ok=True)
        stem, extension = os.path.splitext(os.path.basename(target))
        for number in count():
            name = f'{stem}_{number}{extension}' if number else stem + extension
            target = os.path.join(directory, name)
            try:
                output = open(target, 'xb')
            except FileExistsError:
                continue
            try:
                with output, open(filepath, 'rb') as source:
                    shutil.copyfileobj(source, output)
                shutil.copystat(filepath, target)
            except OSError:
                os.unlink(target)
                raise
            return True

    def report_summary(self, feedback, total, counts, enabled):
        feedback.pushInfo(self.tr('Photo import summary', 'Resumo da importação de fotos'))
        labels = [
            ('found', self.tr('Photos found', 'Fotos encontradas')),
            ('processed', self.tr('Photos processed', 'Fotos processadas')),
            ('imported', self.tr('Photos imported', 'Fotos importadas')),
            ('EXIF', self.tr('Coordinates from EXIF', 'Coordenadas do EXIF')),
            ('XMP', self.tr('Coordinates from XMP', 'Coordenadas do XMP')),
            ('no_gps', self.tr('Photos without a valid geotag', 'Fotos sem geotag válida')),
            ('unreadable', self.tr('Unreadable or corrupt images', 'Imagens ilegíveis ou corrompidas')),
            ('no_alt', self.tr('Imported photos without valid altitude', 'Fotos importadas sem altitude válida')),
            ('copied', self.tr('Files copied', 'Arquivos copiados')),
            ('copy_errors', self.tr('Copy failures', 'Falhas de cópia')),
            ('insert_errors', self.tr('Feature insertion failures', 'Falhas de inserção de feições')),
        ]
        for option, key, label in (
            (self.YPR, 'ypr', self.tr('Photos with camera orientation', 'Fotos com orientação da câmera')),
            (self.CAMERA, 'camera', self.tr('Photos with physical camera parameters', 'Fotos com parâmetros físicos da câmera')),
            (self.EXPOSURE, 'exposure', self.tr('Photos with exposure parameters', 'Fotos com parâmetros de exposição')),
            (self.POSITION, 'rtk', self.tr('Photos with RTK information', 'Fotos com informações RTK')),
        ):
            if option in enabled:
                labels.append((key, label))
        counts['found'] = total
        for key, label in labels:
            feedback.pushInfo(f'{label}: {counts[key]}')

    def map_tip_template(self):
        name = QgsExpression.quotedColumnRef(self.tr('name'))
        path = QgsExpression.quotedColumnRef(self.tr('path'))
        quote = QgsExpression.quotedString

        def replacements(expression, pairs):
            chars = ','.join(quote(a) for a, _ in pairs)
            values = ','.join(quote(b) for _, b in pairs)
            return f'replace({expression}, array({chars}), array({values}))'

        caption = replacements(name, (('&', '&amp;'), ('<', '&lt;'), ('>', '&gt;')))
        if os.name == 'nt':
            path = f"replace({path}, char(92), '/')"
        encoded = replacements(path, [(c, f'%{ord(c):02X}') for c in '% #?&"\'<>\t\r\n\\'])
        url = f"""with_variable('photo_path', {encoded},
            CASE WHEN left(@photo_path, 2) = '//' THEN 'file:' || @photo_path
                 WHEN regexp_match(@photo_path, '^[A-Za-z]:/') > 0 THEN 'file:///' || @photo_path
                 WHEN left(@photo_path, 1) = '/' THEN 'file://' || @photo_path
            END)"""
        return f'[% {caption} %]<br><img src="[% {url} %]" width="450">'

    def postProcessAlgorithm(self, context, feedback):
        layer = QgsProcessingUtils.mapLayerFromString(self.SAIDA, context)
        if layer is None or feedback.isCanceled():
            return {self.OUTPUT: self.SAIDA}

        params = { 'LAYER' : layer, 'STYLE_POINT' : self.ESTILO, 'STYLE_LINE' : 0, 'STYLE_POLYGON' : 0 }
        processing.run("lftools:magicstyles", params)

        layer.setMapTipTemplate(self.map_tip_template())

        renderer3d = simbologiaPontos3D()
        layer.setRenderer3D(renderer3d)
        layer.trigger3DUpdate()
        layer.triggerRepaint() 

        return {self.OUTPUT: self.SAIDA}
