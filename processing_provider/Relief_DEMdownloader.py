# -*- coding: utf-8 -*-

"""
Relief_DEMdownloader.py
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
__date__ = '2024-11-09'
__copyright__ = '(C) 2024, Leandro França'

import logging
from qgis.core import (
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsGeometry,
    QgsPoint,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterBoolean,
    QgsProcessingParameterEnum,
    QgsProcessingParameterExtent,
    QgsProcessingParameterFileDestination,
    QgsProcessingUtils,
    QgsProject,
    QgsRasterLayer,
)
from lftools.geocapt.imgs import Imgs
from lftools.geocapt.cartography import reprojectPoints, gerar_tiles, folder_10x10_for_tile
from lftools.geocapt.dem import ANADEM_tiles, COPDEM30_tiles, FABDEM_tiles, GMTED_tiles, SRTM_tiles
from lftools.translations.translate import translate
import os
import gzip
import shutil
import processing
from lftools.geocapt.network import download, save_download, HttpError, Cancelled
import urllib.parse
import json
import math
import uuid
import tempfile
from osgeo import gdal
from qgis.PyQt.QtGui import QIcon

class DEMdownloader(QgsProcessingAlgorithm):

    LOC = QgsApplication.locale()[:2]

    def tr(self, *string):
        return translate(string, self.LOC)

    def createInstance(self):
        return DEMdownloader()

    def name(self):
        return 'DEMdownloader'.lower()

    def displayName(self):
        return self.tr('DEM Downloader', 'Baixar MDE')

    def group(self):
        return self.tr('Relief', 'Relevo')

    def groupId(self):
        return 'relief'

    def tags(self):
        return 'GeoOne,gem15,gem-15,google,stac,cog,dem,dsm,dtm,mde,mdt,baixar,srtm,fabdem,anadem,copernicus,opentopography,topography,topografia,open,download,mds,terreno,relevo,elevation,height,elevação'.split(',')

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'images/contours.png'))

    txt_en = '''A tool that streamlines the download of Digital Elevation Models (DEMs), allowing the user to define the area of interest directly in QGIS. It supports access to FABDEM and other modern DEMs, automatically generating the exact clipped extent for immediate use in your projects. GEM-15 provides DTM, single-band DSM and original multiband DSM at 15 m in a local UTM CRS (EGM96 heights).'''
    txt_pt = '''Ferramenta que simplifica o download de Modelos Digitais de Elevação (MDE), permitindo ao usuário definir a área de interesse diretamente no QGIS. Suporta o acesso ao FABDEM e a outros MDEs modernos, gerando automaticamente o recorte exato da extensão selecionada para uso imediato em seus projetos. O GEM-15 oferece MDT, MDS de uma banda e MDS multibanda original, a 15 m em UTM local (altitudes EGM96).'''
    figure = 'images/tutorial/relief_download.jpg'

    def shortHelpString(self):
        social_BW = Imgs().social_BW
        footer = '''<div align="center">
                      <img src="'''+ os.path.join(os.path.dirname(os.path.dirname(__file__)), self.figure) +'''">
                      </div>
                      <div align="right">
                      <small>Credits:</small>
                      <small>FABDEM - global 30 m bare-earth DEM derived from Copernicus GLO-30 developed by Hawker et al., 2022. University of Bristol.</small>
                      <small>ANADEM - digital terrain model for South America developed by Laipelt, L. et al., 2024. ANA/UFRGS. 2024.</small>
                      <small>GMTED2010 - Global Multi-resolution Terrain Elevation Data 2010. USGS / NGA.</small>
                      <small>SRTM - Shuttle Radar Topography Mission global DEM.</small>
                      <small>Copernicus DEM GLO-30 - Global 30 m DEM derived from WorldDEM.</small>
                      <p align="right">
                      <b>'''+self.tr('Author: Leandro Franca', 'Autor: Leandro França')+'''</b>
                      </p>'''+ social_BW + '''</div>
                    </div>'''
        return self.tr(self.txt_en, self.txt_pt) + footer

    EXTENT = 'EXTENT'
    DATASET = 'DATASET'
    OUTPUT = 'OUTPUT'
    OPEN = 'OPEN'
    STYLE = 'STYLE'

    dataset = ['SRTM - Global - 1 arc sec',
               'Copernicus DEM GLO-30 - Global - 1 arc sec',
               'FABDEM - Global - 1 arc sec',
               'ANADEM - South America - 1 arc sec',
               'GMTED2010 - Global - 30 arc sec',
               'Google GEM-15 - DTM - 15 m',
               'Google GEM-15 - DSM - 15 m (1 band)',
               'Google GEM-15 - DSM - 15 m (5 bands)'
               ]

    def initAlgorithm(self, config=None):

        # INPUT
        self.addParameter(
            QgsProcessingParameterExtent(
                self.EXTENT,
                self.tr('Extent', 'Extensão')
            )
        )

        self.addParameter(
            QgsProcessingParameterEnum(
                self.DATASET,
                self.tr('DEM', 'MDE'),
                options = self.dataset,
                defaultValue= 0
            )
        )

        estilos = [
                self.tr('No style', 'Sem estilo'),
                self.tr('Elevation', 'Elevação') + ' 1',
                self.tr('Elevation', 'Elevação') + ' 2',
                self.tr('Temperature', 'Temperatura')
            ]

        self.addParameter(
            QgsProcessingParameterEnum(
                self.STYLE,
                self.tr('Symbology', 'Simbologia'),
                options = estilos,
                defaultValue= 1
            )
        )

        self.addParameter(
            QgsProcessingParameterBoolean(
                self.OPEN,
                self.tr('Load output raster', 'Carregar MDE'),
                defaultValue= True
            )
        )

        # OUTPUT
        self.addParameter(
            QgsProcessingParameterFileDestination(
                self.OUTPUT,
                self.tr('Digital Elevation Model (DEM)', 'Modelo Digital de Elevação (MDE)'),
                fileFilter = 'GeoTIFF (*.tif)'
            )
        )

    def processAlgorithm(self, parameters, context, feedback):

        self.CAMINHO = None
        self.CARREGAR = False
        mde = self.parameterAsEnum(parameters, self.DATASET, context)
        if mde in (5, 6, 7):
            return self.download_gem15(parameters, context, feedback, mde)

        extensao = self.parameterAsExtent(
        parameters,
        self.EXTENT,
        context
        )
        y_min = extensao.yMinimum()
        y_max = extensao.yMaximum()
        x_min = extensao.xMinimum()
        x_max = extensao.xMaximum()

        ProjectCRS = QgsProject.instance().crs()
        if not ProjectCRS.isGeographic():
            crsGeo = QgsCoordinateReferenceSystem("EPSG:4326")
            coordinateTransformer = QgsCoordinateTransform(
                ProjectCRS,
                crsGeo,
                QgsProject.instance()
            )
            MinPoint = reprojectPoints(QgsGeometry(QgsPoint(x_min, y_min)), coordinateTransformer)
            MaxPoint = reprojectPoints(QgsGeometry(QgsPoint(x_max, y_max)), coordinateTransformer)
            MinPoint = MinPoint.asPoint()
            MaxPoint = MaxPoint.asPoint()
            lon_min, lat_min = MinPoint.x(), MinPoint.y()
            lon_max, lat_max = MaxPoint.x(), MaxPoint.y()
        else:
            lon_min, lat_min = x_min, y_min
            lon_max, lat_max = x_max, y_max
        
        mde = self.parameterAsEnum(
            parameters,
            self.DATASET,
            context
        )

        self.simbologia = self.parameterAsEnum(
            parameters,
            self.STYLE,
            context
        )

        self.datasetName = self.dataset[mde]

        Tiles = [SRTM_tiles, COPDEM30_tiles, FABDEM_tiles, ANADEM_tiles, GMTED_tiles]
        dataset = Tiles[mde]
        
        Output = self.parameterAsFileOutput(
            parameters,
            self.OUTPUT,
            context
        )

        Carregar = self.parameterAsBool(
            parameters,
            self.OPEN,
            context
        )

        # Listar datasets a partir da extensão
        if mde in [0, 1, 2, 3]:  # SRTM, Copernicus, FABDEM, ANADEM
            tiles = gerar_tiles(lat_min, lat_max, lon_min, lon_max)

        elif mde == 4:  # GMTED2010
            tiles = gerar_tiles(
                lat_min, lat_max, lon_min, lon_max,
                lat0=-56.0, lon0=-180.0,
                step_lat=20.0,
                step_lon=30.0
            )
        
        max_tiles = 4 if mde in [0, 1, 2, 3] else 9
        if len(tiles) > max_tiles:
            raise QgsProcessingException(
                self.tr("Define a smaller extent on the map!",
                        "Defina uma extensão menor no mapa!")
            )
        
        out_folder = os.path.dirname(Output)
        rasters = []

        for k, tile in enumerate(tiles):

            if feedback.isCanceled():
                break

            tile_exists = tile in dataset

            if not tile_exists:
                feedback.reportError(f"[{k+1}/{len(tiles)}] {tile} is not in the dataset!")
                continue

            # Montar nome e URL conforme o dataset
            if mde == 2:  # FABDEM
                pasta = folder_10x10_for_tile(tile) + '_FABDEM_V1-2'
                tile_name = f"{tile}_FABDEM_V1-2.tif"
                url = f"https://huggingface.co/buckets/links-ads/fabdem/resolve/tiles/{pasta}/{tile_name}"

            elif mde == 3:  # ANADEM
                pasta = folder_10x10_for_tile(tile) + '_ANADEM_V1'
                tile_name = f"{tile}_ANADEM_V1.tif"
                url = f"https://huggingface.co/datasets/GeoOne/anadem-v1/resolve/main/tiles/{pasta}/{tile_name}?download=true"

            elif mde == 4:  # GMTED2010
                tile_name = f"{tile}_GMTED2010_be30.tif"
                url = f"https://huggingface.co/datasets/GeoOne/GMTED2010/resolve/main/{tile_name}?download=1"

            elif mde == 0:  # SRTM
                tile_name, url = self.srtm_url(tile)

            elif mde == 1:  # Copernicus DEM
                tile_name, url = self.copdem_url(tile)

            try:
                out_path = os.path.join(out_folder, tile_name)
                feedback.pushInfo(
                    f"[{k+1}/{len(tiles)}] " +
                    self.tr("Downloading file", "Baixando arquivo") +
                    f" {tile_name} ..."
                )
                hosts = ('s3.amazonaws.com', 'copernicus-dem-30m.s3.amazonaws.com',
                         'huggingface.co', 'cdn-lfs.huggingface.co', 'cdn-lfs.hf.co',
                         'cdn-lfs-us-1.hf.co', 'cas-bridge.xethub.hf.co',
                         'us.aws.cdn.hf.co', 'eu.aws.cdn.hf.co')
                save_download(url, out_path, feedback, hosts, 2 * 1024**3)

                # Tratamento específico do SRTM
                if mde == 0:
                    feedback.pushInfo(
                         f"[{k+1}/{len(tiles)}] " +
                         self.tr("Decompressing file", "Descompactando arquivo") +
                         f" {tile_name} ..."
                    )
                    hgt_path = self.gunzip_file(out_path)
                    try:
                        os.remove(out_path)  # remove o .gz após descompactar
                    except Exception:
                        logging.getLogger(__name__).debug('Relief_DEMdownloader: os.remove', exc_info=True)
                    rasters += [hgt_path]
                else:
                    rasters += [out_path]

            except Cancelled:
                return {}
            except Exception as e:
                feedback.reportError(
                    f"[{k+1}/{len(tiles)}] " +
                    self.tr("Problem downloading", "Problema ao baixar") +
                    f" {tile_name}! {str(e)}"
                )

        # Mesclar arquivos temporários baixados (gera VRT se > 1)
        if not rasters:
            raise QgsProcessingException(self.tr("No raster was downloaded!", "Nenhum raster foi baixado!"))

        if len(rasters) == 1:
            mosaic_src = rasters[0]
        else:
            vrt_path = QgsProcessingUtils.generateTempFilename("mosaic.vrt")
            processing.run(
                "gdal:buildvirtualraster",
                {
                    "INPUT": rasters,
                    "RESOLUTION": 0,      # average / highest? (0 = highest)
                    "SEPARATE": False,
                    "ADD_ALPHA": False,
                    "ASSIGN_CRS": None,
                    "RESAMPLING": 0,      # nearest
                    "SRC_NODATA": None,
                    "EXTRA": "",
                    "OUTPUT": vrt_path
                },
                context=context,
                feedback=feedback
            )
            mosaic_src = vrt_path

        # Recortar o mosaico pela extensão (em WGS84) e salvar como output
        extent_str = f"{lon_min},{lon_max},{lat_min},{lat_max}"

        processing.run(
            "gdal:cliprasterbyextent",
            {
                "INPUT": mosaic_src,
                "PROJWIN": extent_str,
                # "OVERCRS": False,
                "NODATA": -9999,
                "CROP_TO_CUTLINE": False,
                "DATA_TYPE": 0,  # manter tipo original
                "EXTRA": "",
                "OUTPUT": Output
            },
            context=context,
            feedback=feedback
        )

        for rst in rasters:
            try:
                os.remove(rst)
            except Exception:
                logging.getLogger(__name__).debug('Relief_DEMdownloader: os.remove', exc_info=True)

        
        feedback.pushInfo(self.tr('Operation completed successfully!', 'Operação finalizada com sucesso!'))
        feedback.pushInfo(self.tr('Leandro Franca - Cartographic Engineer', 'Leandro França - Eng Cart'))

        self.CAMINHO = Output
        self.CARREGAR = Carregar
        return {self.OUTPUT: Output}

    
    # GEM-15: STAC addressing and COG access. Reference implementation:
    # GEM-15 Elevation Downloader, Pedro Branco (GPL-2.0 or later),
    # https://github.com/ColdLabs/qgis-gem15-elevation
    GEM15_ROOT = ('https://storage.googleapis.com/climate-and-sustainability/'
                  'gem-15/stac/gem-15')

    @classmethod
    def gem15_item_url(cls, lon, lat):
        def number(n, group=False):
            return ('m' + str(-n)) if n < 0 else (('p' if group else '') + str(n))
        cell = 'w' + number(lon) + 's' + number(lat)
        group = number(lat // 10 * 10, True) + '_' + number(lon // 10 * 10, True)
        return f'{cls.GEM15_ROOT}/{group}/{cell}/{cell}.json'

    def download_gem15(self, parameters, context, feedback, mde):
        extent = self.parameterAsExtent(parameters, self.EXTENT, context,
                                        QgsCoordinateReferenceSystem('EPSG:4326'))
        west, south, east, north = (extent.xMinimum(), extent.yMinimum(),
                                    extent.xMaximum(), extent.yMaximum())
        if not all(math.isfinite(v) for v in (west, south, east, north)) or not (
                -180 <= west < east <= 180 and -90 <= south < north <= 90):
            raise QgsProcessingException(self.tr('Invalid extent or antimeridian crossing.',
                                                  'Extensão inválida ou cruzamento do antimeridiano.'))
        cells = [(x, y) for y in range(max(-60, math.floor(south)), min(84, math.ceil(north)))
                 for x in range(math.floor(west), math.ceil(east))]
        if not cells:
            raise QgsProcessingException(self.tr('Outside GEM-15 coverage.', 'Fora da cobertura GEM-15.'))
        if len(cells) > 4:
            raise QgsProcessingException(self.tr('Define a smaller extent on the map!',
                                                  'Defina uma extensão menor no mapa!'))
        output = self.parameterAsFileOutput(parameters, self.OUTPUT, context)
        self.CARREGAR = self.parameterAsBool(parameters, self.OPEN, context)
        self.simbologia = self.parameterAsEnum(parameters, self.STYLE, context)
        self.datasetName = self.dataset[mde]
        asset_key = 'dtm' if mde == 5 else 'dsm'
        expected = 5 if mde == 7 else 1
        records = []
        for i, (lon, lat) in enumerate(cells):
            if feedback.isCanceled():
                return {}
            item_url = self.gem15_item_url(lon, lat)
            feedback.pushInfo(f'[{i+1}/{len(cells)}] STAC: {item_url}')
            try:
                blocks = download(item_url, 8 * 1024**2, feedback, ('storage.googleapis.com',))
                item = json.loads(b''.join(blocks))
                asset = item['assets'][asset_key]
                url = urllib.parse.urljoin(item_url, asset['href'])
                if url.startswith('gs://'):
                    url = 'https://storage.googleapis.com/' + url[5:]
                if urllib.parse.urlsplit(url).netloc != 'storage.googleapis.com' or not url.startswith('https://'):
                    raise ValueError('Expected HTTPS COG URL')
                epsg = int(item['properties']['proj:epsg'])
                records.append((lon, lat, url, epsg, asset))
            except Cancelled:
                return {}
            except HttpError as exc:
                if exc.code == 404:
                    feedback.reportError(self.tr('No coverage: ', 'Sem cobertura: ') + item_url)
                    continue
                raise QgsProcessingException(f'STAC HTTP {exc.code}: {item_url}') from exc
            except (OSError, ValueError, KeyError, TypeError) as exc:
                raise QgsProcessingException(f'STAC: {item_url}: {exc}') from exc
            feedback.setProgress(10 * (i+1) / len(cells))
        if not records:
            raise QgsProcessingException(self.tr('No GEM-15 raster found!', 'Nenhum raster GEM-15 encontrado!'))
        # Use the native UTM CRS of the cell closest to the extent centre.
        cx, cy = (west + east)/2, (south + north)/2
        central = min(records, key=lambda r: (r[0]+0.5-cx)**2 + (r[1]+0.5-cy)**2)
        dst = QgsCoordinateReferenceSystem(f'EPSG:{central[3]}')
        if not dst.isValid() or dst.isGeographic():
            raise QgsProcessingException('Invalid GEM-15 UTM CRS')
        feedback.pushInfo(f'GEM-15: {dst.authid()}, 15 m; EGM96; {expected} band(s)')
        config = {'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR',
                  'GDAL_HTTP_MERGE_CONSECUTIVE_RANGES': 'YES',
                  'GDAL_HTTP_MAX_RETRY': '2', 'GDAL_HTTP_RETRY_DELAY': '1',
                  'GDAL_HTTP_TIMEOUT': '60'}
        old = {k: gdal.GetThreadLocalConfigOption(k, None) for k in config}
        vrts, sources = [], []
        descriptions = None
        out = src = vrt = band = None
        tmp = None
        def callback(complete, message, data):
            feedback.setProgress(20 + 79 * complete)
            return 0 if feedback.isCanceled() else 1
        try:
            for k, v in config.items():
                gdal.SetThreadLocalConfigOption(k, v)
            for lon, lat, url, epsg, asset in records:
                if feedback.isCanceled():
                    return {}
                src = gdal.Open('/vsicurl/' + url, gdal.GA_ReadOnly)
                if src is None or src.RasterCount != (1 if mde == 5 else 5):
                    raise RuntimeError('Unexpected GEM-15 band count: ' + url)
                # Preserve source order. Never infer percentile positions from
                # the Earth Engine catalog (its order may differ from the COG).
                stac_bands = asset.get('raster:bands') or asset.get('eo:bands') or asset.get('bands') or []
                names = []
                for j in range(1, expected+1):
                    band = src.GetRasterBand(j)
                    name = band.GetDescription()
                    if not name and len(stac_bands) >= j:
                        name = stac_bands[j-1].get('name') or stac_bands[j-1].get('description')
                    names.append(name or ('dtm' if mde == 5 else 'dsm' if j == 1 else ''))
                    band = None
                if descriptions is None:
                    descriptions = names
                elif any(a and b and a != b for a, b in zip(descriptions, names)):
                    raise RuntimeError('Inconsistent GEM-15 band descriptions: ' + url)
                else:
                    descriptions = [a or b for a, b in zip(descriptions, names)]
                path = '/vsimem/lftools_gem15_' + uuid.uuid4().hex + '.vrt'
                vrts.append(path)
                vrt = gdal.BuildVRT(path, [src], bandList=list(range(1, expected+1)))
                if vrt is None:
                    raise RuntimeError(gdal.GetLastErrorMsg())
                vrt = None
                src = None
                sources.append(path)
            # Write to a temporary sibling file; publish only after success.
            fd, tmp = tempfile.mkstemp(prefix='gem15_', suffix='.tif',
                                       dir=os.path.dirname(os.path.abspath(output)))
            os.close(fd)
            os.remove(tmp)
            out = gdal.Warp(tmp, sources, options=gdal.WarpOptions(
                format='GTiff', dstSRS=dst.authid(),
                outputBounds=(west, south, east, north), outputBoundsSRS='EPSG:4326',
                xRes=15, yRes=15, targetAlignedPixels=True,
                resampleAlg='near', dstNodata=float('nan'),
                outputType=gdal.GDT_Float32, multithread=False,
                # Treat NoData independently for each statistical band.
                warpOptions=['UNIFIED_SRC_NODATA=NO'],
                creationOptions=['COMPRESS=DEFLATE', 'PREDICTOR=3', 'TILED=YES', 'BIGTIFF=IF_SAFER'],
                callback=callback))
            if feedback.isCanceled():
                return {}
            if out is None or out.RasterCount != expected:
                raise RuntimeError(gdal.GetLastErrorMsg() or 'Unexpected output band count')
            out.SetMetadataItem('SOURCE', 'Google GEM-15 (experimental)')
            out.SetMetadataItem('ATTRIBUTION', 'This dataset is produced by Google')
            out.SetMetadataItem('LICENSE', 'CC BY 4.0')
            out.SetMetadataItem('VERTICAL_DATUM', 'EGM96 (EPSG:5773)')
            out.SetMetadataItem('DOI', '10.31223/X55N75')
            out.SetMetadataItem('SOURCE_URLS', '\n'.join(r[2] for r in records))
            out.SetMetadataItem('RESAMPLING', 'Nearest neighbour')
            for j, name in enumerate(descriptions, 1):
                band = out.GetRasterBand(j)
                if name:
                    band.SetDescription(name)
                band.SetUnitType('m')
                band = None
            out.FlushCache()
            out = None
            if feedback.isCanceled():
                return {}
            os.replace(tmp, output)
            tmp = None
        except (RuntimeError, OSError, ValueError) as exc:
            if feedback.isCanceled():
                return {}
            raise QgsProcessingException(f'GEM-15: {exc}') from exc
        finally:
            band = out = vrt = src = None
            for path in vrts:
                gdal.Unlink(path)
            for k, v in old.items():
                gdal.SetThreadLocalConfigOption(k, v)
            if tmp:
                for path in (tmp, tmp + '.aux.xml'):
                    try:
                        os.remove(path)
                    except OSError:
                        pass
        if mde == 7 and self.simbologia == 0:
            feedback.pushInfo(self.tr('Multiband raster: select a band for display in QGIS.',
                                      'Raster multibanda: selecione uma banda para visualização no QGIS.'))
        self.CAMINHO = output
        feedback.setProgress(100)
        feedback.pushInfo(self.tr('Operation completed successfully!', 'Operação finalizada com sucesso!'))
        return {self.OUTPUT: output}

    def srtm_tile_name(self, tile):
        return f"{tile}.hgt.gz"

    def srtm_url(self, tile):
        pasta = tile[:3]  # ex.: S07, N00
        tile_name = self.srtm_tile_name(tile)
        return tile_name, f"https://s3.amazonaws.com/elevation-tiles-prod/skadi/{pasta}/{tile_name}"

    def copdem_tile_name(self, tile):
        # tile no formato N00E000
        lat_tag = tile[:3]   # N00 / S07
        lon_tag = tile[3:]   # E000 / W035
        lat_num = lat_tag[1:]
        lon_num = lon_tag[1:]
        lat_hemi = lat_tag[0]
        lon_hemi = lon_tag[0]
        return f"Copernicus_DSM_COG_10_{lat_hemi}{lat_num}_00_{lon_hemi}{lon_num}_00_DEM.tif"

    def copdem_url(self, tile):
        tile_name = self.copdem_tile_name(tile).replace('.tif', '')
        url = f"https://copernicus-dem-30m.s3.amazonaws.com/{tile_name}/{tile_name}.tif"
        return tile_name + '.tif', url

    def gunzip_file(self, gz_path):
        out_path = gz_path[:-3]  # remove .gz
        with gzip.open(gz_path, 'rb') as f_in:
            with open(out_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        return out_path

    
    def postProcessAlgorithm(self, context, feedback):
        if self.CARREGAR and self.CAMINHO and not feedback.isCanceled():
            rlayer = QgsRasterLayer(self.CAMINHO, self.datasetName)
            QgsProject.instance().addMapLayer(rlayer)
            
            if rlayer.bandCount() > 1 and self.datasetName == self.dataset[7]:
                from qgis.core import QgsSingleBandGrayRenderer
                rlayer.setRenderer(QgsSingleBandGrayRenderer(rlayer.dataProvider(), 1))
            if self.simbologia !=0:
                params = { 'LAYER' : rlayer, 'STYLE_POINT' : 0, 'STYLE_LINE' : 0, 'STYLE_POLYGON' : 0, 'STYLE_RASTER': self.simbologia}
                processing.run("lftools:magicstyles", params)

        return {}
