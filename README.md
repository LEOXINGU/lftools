<!-- PROJECT LOGO -->
<p align="center">
    <img src="https://github.com/LEOXINGU/lftools/blob/main/images/lftools_logo.png" alt="Logo" width="90" height="75">
  <h3 align="center">LF Tools</h3>
  <p align="center">
    <b><i>A comprehensive open-source geospatial toolkit for cartography, surveying, and spatial analysis in QGIS</i></b>
    <br />
  </p>
</p>


### 🚀 Installation Guide (QGIS + LFTools)

Recommended QGIS Version (LTR)

For the best stability and compatibility, it is highly recommended to use **LFTools with the QGIS LTR (Long Term Release) version**.

👉 Download the latest QGIS LTR version here:  
🔗 <a href="https://qgis.org/download/" target="_blank" rel="noopener noreferrer">QGIS Official Download Page</a>


For step-by-step instructions on installing QGIS and the LFTools plugin, watch this tutorial:

🎥 <a href="https://www.youtube.com/watch?v=XOTCQppKQJY&list=PLswoyLl1BbPrRnJhZDEIfwo6-7ECilN8V" target="_blank" rel="noopener noreferrer">QGIS and LFTools Installation Tutorial</a>

---


## ⚠️ Python Dependencies (Pillow / Matplotlib)

During QGIS installation (macOS, Linux, or Windows), the internal Python environment may not include all required libraries. This can cause import errors. A common issue is related to **Pillow (PIL)** or **matplotlib**, especially when running tools like descriptive reports.

If you encounter errors such as:
```
ModuleNotFoundError: No module named 'PIL'  
ModuleNotFoundError: No module named 'matplotlib'
```


### ⚙️ Install using pip (recommended)

Run directly in the QGIS Python Console:
```
import pip  
pip.main(["install", "Pillow"])
```
For matplotlib:
```
import pip  
pip.main(["install", "matplotlib"])
```
👉 This method using **pip** has shown the most reliable results, especially on macOS and Windows.

💡 For more details, follow this step-by-step tutorial:<br> 
🔗 <a href="https://geoone.com.br/corrigir-erros-de-importacao-python-qgis/" target="_blank" rel="noopener noreferrer">How to fix Python import errors in QGIS</a>

---

## 🎥 Tutorials

<div>

🔗 <a href="https://www.youtube.com/watch?v=uuy39iutMhM&list=PLswoyLl1BbPp4zd-M4CmP_B2Qr2ROY3LT&index=1" target="_blank" rel="noopener noreferrer"><b>Watch the LFTools tutorial playlist on YouTube</b></a>


</div>

Explore step-by-step tutorials covering the main tools and workflows available in the LFTools plugin.

---

## Description of each tool

<!-- TABLE OF CONTENTS -->
<details open="open">
  <summary>Set of Tools (English) — 120</summary>
  <ol>
    <li>
      <a href="#en-group-cadastre">Cadastre</a>
      <ul>
        <li><a href="#en-tool-connectpolygons">Connect polygons</a></li>
        <li><a href="#en-tool-frontlotline">Front Lot Lines</a></li>
        <li><a href="#en-tool-geonumbering">Geographic Numbering</a></li>
        <li><a href="#en-tool-numberpolygonsbylines">Number Polygons by Lines</a></li>
        <li><a href="#en-tool-polygonorientation">Orient polygons</a></li>
        <li><a href="#en-tool-adjoinerline">Parcel Boundary Lines</a></li>
        <li><a href="#en-tool-parceltopologycleanup">Parcel Topology Cleanup and Correction</a></li>
        <li><a href="#en-tool-splitpolygon">Split polygon</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-cartography">Cartography</a>
      <ul>
        <li><a href="#en-tool-coord2utmgrid">Coordinates to UTM grid</a></li>
        <li><a href="#en-tool-extent2utmgrid">Extent to UTM grids</a></li>
        <li><a href="#en-tool-framesfromlines">Frames from lines</a></li>
        <li><a href="#en-tool-inom2utmgrid">Name to UTM grid</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-documents">Documents</a>
      <ul>
        <li><a href="#en-tool-areaperimeter">Area and perimeter report</a></li>
        <li><a href="#en-tool-descriptivememorial">Deed description</a></li>
        <li><a href="#en-tool-surveymarkdoc">Geodetic mark report</a></li>
        <li><a href="#en-tool-pointsfromtext">Points from Deed Description</a></li>
        <li><a href="#en-tool-descriptivetable">Synthetic deed description</a></li>
        <li><a href="#en-tool-createtopogeo">TopoGeo - Create Demo</a></li>
        <li><a href="#en-tool-validatetopology">Validate topology</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-drones">Drones</a>
      <ul>
        <li><a href="#en-tool-copyselectedphotos">Copy selected files</a></li>
        <li><a href="#en-tool-exporttodji_kml">Export Flight Area to DJI KML</a></li>
        <li><a href="#en-tool-creategcpfileagisoft">Generate GCP file for Agisoft Metashape</a></li>
        <li><a href="#en-tool-creategcpfile">Generate GCP file for WebODM</a></li>
        <li><a href="#en-tool-exporttocloudcompare">Generate GCP for CloudCompare</a></li>
        <li><a href="#en-tool-georrefadjust">Georeferencing Adjustment</a></li>
        <li><a href="#en-tool-joinfolders">Join folders</a></li>
        <li><a href="#en-tool-overviewsjpeg">Overviews with JPEG compression</a></li>
        <li><a href="#en-tool-photosbyblocks">Photos by blocks</a></li>
        <li><a href="#en-tool-photoshistogrammatch">Photos Histogram Matching</a></li>
        <li><a href="#en-tool-pointcloudadjust">Point cloud adjustment</a></li>
        <li><a href="#en-tool-removealphaband">Remove alpha band</a></li>
        <li><a href="#en-tool-saveasjpeg">Save as JPEG</a></li>
        <li><a href="#en-tool-verticaladjustment">Vertical adjustment</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-easy">Easy</a>
      <ul>
        <li><a href="#en-tool-exportascii">Export expression as ASCII</a></li>
        <li><a href="#en-tool-getattributebylocation">Get attribute by location</a></li>
        <li><a href="#en-tool-magicstyles">Magic Styles</a></li>
        <li><a href="#en-tool-measure_layers">Measure layers</a></li>
        <li><a href="#en-tool-selectbykeyatt">Select by key attribute</a></li>
        <li><a href="#en-tool-coord2layer">Table to point layer</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-gnss">GNSS</a>
      <ul>
        <li><a href="#en-tool-resources">Download and install resources</a></li>
        <li><a href="#en-tool-gnssreport">GNSS processing report</a></li>
        <li><a href="#en-tool-nmea2layer">NMEA to layer</a></li>
        <li><a href="#en-tool-pos2layer">POS file (.pos) to layer</a></li>
        <li><a href="#en-tool-ppp">Precise Point Positioning (PPP)</a></li>
        <li><a href="#en-tool-rinexconverter">RINEX converter</a></li>
        <li><a href="#en-tool-rtkcorrection">RTK Points Correction</a></li>
        <li><a href="#en-tool-stopandgo">Stop and Go</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-hydrology">Hydrology</a>
      <ul>
        <li><a href="#en-tool-watersheddelineation">Delineate watershed</a></li>
        <li><a href="#en-tool-drainagenetwork">Extract drainage network</a></li>
        <li><a href="#en-tool-handmodel">HAND model</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-postgis">PostGIS</a>
      <ul>
        <li><a href="#en-tool-backup">Backup database</a></li>
        <li><a href="#en-tool-changeencoding">Change SQL encoding</a></li>
        <li><a href="#en-tool-clonedb">Clone database</a></li>
        <li><a href="#en-tool-deletedb">Delete database</a></li>
        <li><a href="#en-tool-importraster">Import raster</a></li>
        <li><a href="#en-tool-renamedb">Rename database</a></li>
        <li><a href="#en-tool-restore">Restore database</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-quality">Quality</a>
      <ul>
        <li><a href="#en-tool-accuracy_3d">3D positional accuracy</a></li>
        <li><a href="#en-tool-accuracy_vertical">DEM vertical positional accuracy</a></li>
        <li><a href="#en-tool-accuracy_horizontal">Horizontal positional accuracy</a></li>
        <li><a href="#en-tool-accuracy_pc">Point Cloud positional accuracy</a></li>
        <li><a href="#en-tool-validategeometries">Validate Geometries</a></li>
        <li><a href="#en-tool-validateintraclasstopology">Validate Intraclass Topology</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-raster">Raster</a>
      <ul>
        <li><a href="#en-tool-bandarithmetic">Band Arithmetic</a></li>
        <li><a href="#en-tool-binarythresholding">Binary Thresholding</a></li>
        <li><a href="#en-tool-createholesinraster">Create holes in raster</a></li>
        <li><a href="#en-tool-definenullcell">Define null cells</a></li>
        <li><a href="#en-tool-getpointvalue">Estimate point value from Raster</a></li>
        <li><a href="#en-tool-extractrasterband">Extract raster band</a></li>
        <li><a href="#en-tool-fillrasterwithpatches">Fill with patches</a></li>
        <li><a href="#en-tool-histogrammatching">Histogram matching</a></li>
        <li><a href="#en-tool-compressjpeg">JPEG compression</a></li>
        <li><a href="#en-tool-loadrasterbylocation">Load raster by location</a></li>
        <li><a href="#en-tool-mosaicraster">Mosaic raster</a></li>
        <li><a href="#en-tool-inventoryraster">Raster data inventory</a></li>
        <li><a href="#en-tool-rescaleto8bits">Rescale to 8 bit</a></li>
        <li><a href="#en-tool-bands2rgb">RGB composite</a></li>
        <li><a href="#en-tool-rgb2hsv">RGB to HSV</a></li>
        <li><a href="#en-tool-splitraster">Split raster</a></li>
        <li><a href="#en-tool-supervisedclassification">Supervised classification</a></li>
        <li><a href="#en-tool-zonalstatistics">Zonal Statistics</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-reambulation">Reambulation</a>
      <ul>
        <li><a href="#en-tool-kmlphotos">KML with photos</a></li>
        <li><a href="#en-tool-importphotos">Photos with geotag</a></li>
        <li><a href="#en-tool-resizephotos">Resize photos</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-relief">Relief</a>
      <ul>
        <li><a href="#en-tool-consistentdtm">Consistent DTM (DTM ≤ DSM)</a></li>
        <li><a href="#en-tool-demdifference">DEM difference</a></li>
        <li><a href="#en-tool-demdownloader">DEM Downloader</a></li>
        <li><a href="#en-tool-demfilter">DEM filter</a></li>
        <li><a href="#en-tool-dem2txt">DEM to Text</a></li>
        <li><a href="#en-tool-spotelevation">Generate Spot Elevations</a></li>
        <li><a href="#en-tool-setzfromdem">Set Z coordinate from DEM</a></li>
        <li><a href="#en-tool-thematicslope">Thematic slope</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-spatial-statistics">Spatial Statistics</a>
      <ul>
        <li><a href="#en-tool-centraltendency">Central Tendency</a></li>
        <li><a href="#en-tool-confidenceellipse">Confidence ellipses</a></li>
        <li><a href="#en-tool-randomdist">Gaussian random points</a></li>
        <li><a href="#en-tool-nearestpoints">Nearest points</a></li>
        <li><a href="#en-tool-standarddistance">Standard Distance</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-survey">Survey</a>
      <ul>
        <li><a href="#en-tool-azimuthdistance">Azimuth and distance</a></li>
        <li><a href="#en-tool-planimetry">Closed polygonal</a></li>
        <li><a href="#en-tool-coordtransf2D">Coordinate transformation 2D</a></li>
        <li><a href="#en-tool-estimate3dcoord">Estimate 3D coordinates</a></li>
        <li><a href="#en-tool-localtangentplane">Local Geodetic System transform</a></li>
        <li><a href="#en-tool-traverseadjustment">Traverse adjustment</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-vector">Vector</a>
      <ul>
        <li><a href="#en-tool-calculatepolygonangles">Calculate polygon angles</a></li>
        <li><a href="#en-tool-connectlayers">Connect layers</a></li>
        <li><a href="#en-tool-crosssections">Cross Sections</a></li>
        <li><a href="#en-tool-extendlines">Extend lines</a></li>
        <li><a href="#en-tool-importcad">Import CAD</a></li>
        <li><a href="#en-tool-lightgeometrycleanup">Light Geometry Cleanup</a></li>
        <li><a href="#en-tool-linesequence">Line sequence</a></li>
        <li><a href="#en-tool-linestopolygon">Lines to polygon</a></li>
        <li><a href="#en-tool-directionalmerge">Merge lines in direction</a></li>
        <li><a href="#en-tool-overlapping">Overlapping polygons</a></li>
        <li><a href="#en-tool-pointstopolygon">Points to polygon</a></li>
        <li><a href="#en-tool-reprojectgpkg">Reproject GeoPackage</a></li>
        <li><a href="#en-tool-reversevertexorder">Reverse vertex order</a></li>
        <li><a href="#en-tool-sequencepoints">Sequence points</a></li>
      </ul>
    </li>
    <li>
      <a href="#en-group-vr-360">VR 360°</a>
      <ul>
        <li><a href="#en-tool-cubemap2equiretangular">Cubemap to Equirectangular</a></li>
        <li><a href="#en-tool-equiretangular2cubemap">Equirectangular to Cubemap</a></li>
        <li><a href="#en-tool-extractperspectiveview">Extract Perspective View</a></li>
      </ul>
    </li>
  </ol>
</details>

<!-- TABLE OF CONTENTS -->
<details open="open">
  <summary>Conjunto de ferramentas (Português do Brasil) — 120</summary>
  <ol>
    <li>
      <a href="#pt-group-agrimensura">Agrimensura</a>
      <ul>
        <li><a href="#pt-tool-azimuthdistance">Azimute e distância</a></li>
        <li><a href="#pt-tool-estimate3dcoord">Estimar coordenadas 3D</a></li>
        <li><a href="#pt-tool-traverseadjustment">Poligonal enquadrada</a></li>
        <li><a href="#pt-tool-planimetry">Poligonal fechada</a></li>
        <li><a href="#pt-tool-coordtransf2D">Transformação de coordenadas 2D</a></li>
        <li><a href="#pt-tool-localtangentplane">Transformação para SGL</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-cadastro">Cadastro</a>
      <ul>
        <li><a href="#pt-tool-connectpolygons">Conectar polígonos</a></li>
        <li><a href="#pt-tool-splitpolygon">Dividir polígono</a></li>
        <li><a href="#pt-tool-parceltopologycleanup">Limpeza e Correção Topológica de Lotes</a></li>
        <li><a href="#pt-tool-adjoinerline">Linhas de Confrontantes</a></li>
        <li><a href="#pt-tool-frontlotline">Linhas de Testada</a></li>
        <li><a href="#pt-tool-geonumbering">Numerar geograficamente</a></li>
        <li><a href="#pt-tool-numberpolygonsbylines">Numerar Polígonos por Linhas</a></li>
        <li><a href="#pt-tool-polygonorientation">Orientar polígonos</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-cartografia">Cartografia</a>
      <ul>
        <li><a href="#pt-tool-coord2utmgrid">Coordenadas para moldura UTM</a></li>
        <li><a href="#pt-tool-extent2utmgrid">Extensão para molduras UTM</a></li>
        <li><a href="#pt-tool-framesfromlines">Molduras a partir de linhas</a></li>
        <li><a href="#pt-tool-inom2utmgrid">Nome para moldura UTM</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-documentos">Documentos</a>
      <ul>
        <li><a href="#pt-tool-descriptivememorial">Memorial descritivo</a></li>
        <li><a href="#pt-tool-descriptivetable">Memorial sintético</a></li>
        <li><a href="#pt-tool-surveymarkdoc">Monografia de marco geodésico</a></li>
        <li><a href="#pt-tool-areaperimeter">Planilha de área e perímetro</a></li>
        <li><a href="#pt-tool-pointsfromtext">Reconstituição de Memorial</a></li>
        <li><a href="#pt-tool-createtopogeo">TopoGeo - Criar Demo</a></li>
        <li><a href="#pt-tool-validatetopology">Validar topologia</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-drones">Drones</a>
      <ul>
        <li><a href="#pt-tool-pointcloudadjust">Ajuste de Nuvem de Pontos</a></li>
        <li><a href="#pt-tool-georrefadjust">Ajuste do Georreferenciamento</a></li>
        <li><a href="#pt-tool-verticaladjustment">Ajuste Vertical</a></li>
        <li><a href="#pt-tool-photoshistogrammatch">Casar histogramas de fotos</a></li>
        <li><a href="#pt-tool-copyselectedphotos">Copiar arquivos selecionados</a></li>
        <li><a href="#pt-tool-exporttodji_kml">Exportar área de voo para KML da DJI</a></li>
        <li><a href="#pt-tool-photosbyblocks">Fotos por blocos</a></li>
        <li><a href="#pt-tool-creategcpfileagisoft">Gerar arquivo de GCP para Agisoft Metashape</a></li>
        <li><a href="#pt-tool-exporttocloudcompare">Gerar arquivo de GCP para o CloudCompare</a></li>
        <li><a href="#pt-tool-creategcpfile">Gerar arquivo de GCP para o WebODM</a></li>
        <li><a href="#pt-tool-joinfolders">Juntar pastas</a></li>
        <li><a href="#pt-tool-overviewsjpeg">Pirâmides com Compressão JPEG</a></li>
        <li><a href="#pt-tool-removealphaband">Remover banda alfa</a></li>
        <li><a href="#pt-tool-saveasjpeg">Salvar como JPEG</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-estatistica-espacial">Estatística Espacial</a>
      <ul>
        <li><a href="#pt-tool-standarddistance">Distância padrão</a></li>
        <li><a href="#pt-tool-confidenceellipse">Elipses de confiança</a></li>
        <li><a href="#pt-tool-randomdist">Pontos aleatórios gaussiano</a></li>
        <li><a href="#pt-tool-nearestpoints">Pontos mais próximos</a></li>
        <li><a href="#pt-tool-centraltendency">Tendência central</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-gnss">GNSS</a>
      <ul>
        <li><a href="#pt-tool-rinexconverter">Conversor RINEX</a></li>
        <li><a href="#pt-tool-rtkcorrection">Correção de Pontos RTK</a></li>
        <li><a href="#pt-tool-resources">Download e instalação de recursos</a></li>
        <li><a href="#pt-tool-nmea2layer">NMEA para camada</a></li>
        <li><a href="#pt-tool-pos2layer">POS para camada</a></li>
        <li><a href="#pt-tool-ppp">Posicionamento por Ponto Preciso (PPP)</a></li>
        <li><a href="#pt-tool-gnssreport">Relatório de processamento GNSS</a></li>
        <li><a href="#pt-tool-stopandgo">Semicinemático (Stop and Go)</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-hidrologia">Hidrologia</a>
      <ul>
        <li><a href="#pt-tool-watersheddelineation">Delimitar bacia hidrográfica</a></li>
        <li><a href="#pt-tool-drainagenetwork">Extrair rede de drenagem</a></li>
        <li><a href="#pt-tool-handmodel">Modelo HAND</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-mao-na-roda">Mão na Roda</a>
      <ul>
        <li><a href="#pt-tool-magicstyles">Estilos Mágicos</a></li>
        <li><a href="#pt-tool-exportascii">Exportar expressão como ASCII</a></li>
        <li><a href="#pt-tool-measure_layers">Medir camadas</a></li>
        <li><a href="#pt-tool-getattributebylocation">Pegar atributo pela localização</a></li>
        <li><a href="#pt-tool-coord2layer">Planilha para camada de pontos</a></li>
        <li><a href="#pt-tool-selectbykeyatt">Selecionar por atributo chave</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-postgis">PostGIS</a>
      <ul>
        <li><a href="#pt-tool-backup">Backup de BD</a></li>
        <li><a href="#pt-tool-clonedb">Clonar BD</a></li>
        <li><a href="#pt-tool-deletedb">Deletar BD</a></li>
        <li><a href="#pt-tool-importraster">Importar raster</a></li>
        <li><a href="#pt-tool-renamedb">Renomear BD</a></li>
        <li><a href="#pt-tool-restore">Restaurar BD</a></li>
        <li><a href="#pt-tool-changeencoding">Trocar codificação de SQL</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-qualidade">Qualidade</a>
      <ul>
        <li><a href="#pt-tool-accuracy_3d">Acurácia posicional 3D</a></li>
        <li><a href="#pt-tool-accuracy_vertical">Acurácia posicional altimétrica de MDE</a></li>
        <li><a href="#pt-tool-accuracy_pc">Acurácia posicional de Nuvem de Pontos</a></li>
        <li><a href="#pt-tool-accuracy_horizontal">Acurácia posicional planimétrica</a></li>
        <li><a href="#pt-tool-validategeometries">Validar Geometrias</a></li>
        <li><a href="#pt-tool-validateintraclasstopology">Validar Topologia Intraclasse</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-raster">Raster</a>
      <ul>
        <li><a href="#pt-tool-bandarithmetic">Aritmética de bandas</a></li>
        <li><a href="#pt-tool-loadrasterbylocation">Carregar raster pela localização</a></li>
        <li><a href="#pt-tool-histogrammatching">Casamento de Histograma</a></li>
        <li><a href="#pt-tool-supervisedclassification">Classificação supervisionada</a></li>
        <li><a href="#pt-tool-bands2rgb">Composição RGB</a></li>
        <li><a href="#pt-tool-compressjpeg">Compressão JPEG</a></li>
        <li><a href="#pt-tool-definenullcell">Definir pixel nulo</a></li>
        <li><a href="#pt-tool-splitraster">Dividir raster</a></li>
        <li><a href="#pt-tool-createholesinraster">Esburacar raster</a></li>
        <li><a href="#pt-tool-zonalstatistics">Estatísticas zonais</a></li>
        <li><a href="#pt-tool-getpointvalue">Estimar valor de ponto a partir de Raster</a></li>
        <li><a href="#pt-tool-extractrasterband">Extrair banda de raster</a></li>
        <li><a href="#pt-tool-inventoryraster">Inventário de dados raster</a></li>
        <li><a href="#pt-tool-binarythresholding">Limiarização Binária</a></li>
        <li><a href="#pt-tool-mosaicraster">Mosaicar raster</a></li>
        <li><a href="#pt-tool-rescaleto8bits">Reescalonar para 8 bits</a></li>
        <li><a href="#pt-tool-fillrasterwithpatches">Remendar vazios de raster</a></li>
        <li><a href="#pt-tool-rgb2hsv">RGB para HSV</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-reambulacao">Reambulação</a>
      <ul>
        <li><a href="#pt-tool-importphotos">Fotos com geotag</a></li>
        <li><a href="#pt-tool-kmlphotos">KML com fotos</a></li>
        <li><a href="#pt-tool-resizephotos">Redimensionar fotos</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-relevo">Relevo</a>
      <ul>
        <li><a href="#pt-tool-demdownloader">Baixar MDE</a></li>
        <li><a href="#pt-tool-thematicslope">Declividade temática</a></li>
        <li><a href="#pt-tool-setzfromdem">Definir coordenada Z pelo MDE</a></li>
        <li><a href="#pt-tool-demdifference">Diferença de MDE</a></li>
        <li><a href="#pt-tool-dem2txt">Exportar MDE como Texto</a></li>
        <li><a href="#pt-tool-demfilter">Filtro de MDE</a></li>
        <li><a href="#pt-tool-spotelevation">Gerar Pontos Cotados</a></li>
        <li><a href="#pt-tool-consistentdtm">MDT consistente (MDT ≤ MDS)</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-rv-360">RV 360°</a>
      <ul>
        <li><a href="#pt-tool-cubemap2equiretangular">Cubemap para Equiretangular</a></li>
        <li><a href="#pt-tool-equiretangular2cubemap">Equiretangular para Cubemap (Gerar Faces)</a></li>
        <li><a href="#pt-tool-extractperspectiveview">Extrair vista perspectiva</a></li>
      </ul>
    </li>
    <li>
      <a href="#pt-group-vetor">Vetor</a>
      <ul>
        <li><a href="#pt-tool-calculatepolygonangles">Calcular ângulos de polígono</a></li>
        <li><a href="#pt-tool-connectlayers">Conectar camadas</a></li>
        <li><a href="#pt-tool-extendlines">Estender linhas</a></li>
        <li><a href="#pt-tool-importcad">Importar CAD</a></li>
        <li><a href="#pt-tool-reversevertexorder">Inverter ordem dos vértices</a></li>
        <li><a href="#pt-tool-lightgeometrycleanup">Limpeza Geométrica Leve</a></li>
        <li><a href="#pt-tool-linestopolygon">Linhas para polígono</a></li>
        <li><a href="#pt-tool-directionalmerge">Mesclar linhas na direção</a></li>
        <li><a href="#pt-tool-pointstopolygon">Pontos para polígono</a></li>
        <li><a href="#pt-tool-reprojectgpkg">Reprojetar GeoPackage</a></li>
        <li><a href="#pt-tool-crosssections">Seções transversais</a></li>
        <li><a href="#pt-tool-linesequence">Sequenciar linhas</a></li>
        <li><a href="#pt-tool-sequencepoints">Sequenciar pontos</a></li>
        <li><a href="#pt-tool-overlapping">Sobreposição de polígonos</a></li>
      </ul>
    </li>
  </ol>
</details>

<a name="en-group-cadastre"></a>

## Cadastre

<a name="en-tool-connectpolygons"></a>

### Connect polygons

This tool corrects connectivity between parcels or other adjacent polygon features by snapping vertices and segments within a specified tolerance.<br>Snapping internally uses the native QGIS "Snap geometries to layer" algorithm. The main difference is that this tool adds safety and auditing controls specifically designed for cadastral data processing.<br>Note: This tool does not remove features or correct other topological problems, such as overlaps, small polygons, duplicate geometries, or null geometries. These problems should be handled using specific geometry cleanup and quality control tools.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_connectFeatures.jpg" alt="Connect polygons"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-frontlotline"></a>

### Front Lot Lines

Generates front lot lines from a polygon layer of parcels.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_frontlotline.jpg" alt="Front Lot Lines"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-geonumbering"></a>

### Geographic Numbering

This tool fills in a numeric attribute following a geographic criterion, for example: from north to south and west to east.<br>Note: This algorithm uses the feature centroid to sort geographically.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_geonumbering.jpg" alt="Geographic Numbering"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-numberpolygonsbylines"></a>

### Number Polygons by Lines

This tool numbers polygons according to guide lines. Polygons intersected by each line are sorted following the geometric direction of the line. Lines can optionally be sorted by an attribute field and can also contain an attribute defining the first number of each sequence. If no first-number field is selected, the user defines a general initial value and chooses whether numbering restarts for every line or continues between lines.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_numberpolygonsbylines.jpg" alt="Number Polygons by Lines"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-polygonorientation"></a>

### Orient polygons

This tool orients the geometry of polygon-like features clockwise or counterclockwise, defining the first vertex as the north, south, east, or west.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_orient_polygon.jpg" alt="Orient polygons"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-adjoinerline"></a>

### Parcel Boundary Lines

Generates adjoiner lines from a polygon layer of parcels.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_adjoiners.jpg" alt="Parcel Boundary Lines"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-parceltopologycleanup"></a>

### Parcel Topology Cleanup and Correction

This tool performs a controlled geometric cleanup and topological correction workflow for parcel layers.<br>The workflow can remove null or empty geometries, repair invalid geometries, convert multipart features to singleparts, remove duplicate geometries, remove holes, remove polygons with abnormally small areas, remove excessively narrow polygons (slivers), snap coordinates to a grid, remove duplicate vertices, and adjust connectivity between adjacent polygons.<br>Removed features are recorded in a separate table with their original attributes. Modified or blocked operations are recorded in an audit table.<br>Linear tolerances are always entered in meters. For geographic CRS, grid snapping and connectivity correction are performed in a temporary local metric CRS and the results are transformed back to the original CRS.<br>Note: Automatic corrections are accepted only when the resulting geometry passes safety checks. Remaining topological problems must be reviewed after processing.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_parcelTopologyCleanup.jpg" alt="Parcel Topology Cleanup and Correction"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-splitpolygon"></a>

### Split polygon

Divides a polygon according to the direction of a reference line, using equal parts, a target area, or a percentage. The cut position is calculated iteratively according to the selected area calculation method. The tool also supports concave polygons, holes, and multipart geometries.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_splitpolygon.jpg" alt="Split polygon"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-cartography"></a>

## Cartography

<a name="en-tool-coord2utmgrid"></a>

### Coordinates to UTM grid

This algorithm returns the frame related to a scale of the Brazilian Mapping System. The generated frame, which is a polygon, is calculated from a Point defined by the user.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_coord_utm.jpg" alt="Coordinates to UTM grid"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-extent2utmgrid"></a>

### Extent to UTM grids

This algorithm returns the polygons correspondent to the <b>frames</b> related to a scale of the Brazilian Mapping System from a specific <b>extent</b> definied by the user.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_ext_utm.jpg" alt="Extent to UTM grids"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-framesfromlines"></a>

### Frames from lines

This tool generates frames in the direction of lines, given the measurements of longitudinal distance, transverse distance and overlapping percentage between frames.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_lines_frames.jpg" alt="Frames from lines"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-inom2utmgrid"></a>

### Name to UTM grid

This algorithm returns the polygon correspondent to the frame related to a scale of the Brazilian Mapping System based on the Map Index (MI). Example: MI = 1214-1

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_inom_utm.jpg" alt="Name to UTM grid"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-documents"></a>

## Documents

<a name="en-tool-areaperimeter"></a>

### Area and perimeter report

This tool generates a Report for the Analytical Calculation of Area, Azimuths, Polygon Sides, UTM Projection and Geodetic Coordinates of a Property.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_analytical_results.jpg" alt="Area and perimeter report"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-descriptivememorial"></a>

### Deed description

Elaboration of Deed Description based on vector layers that define a property survey.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_descriptive_memorial.jpg" alt="Deed description"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-surveymarkdoc"></a>

### Geodetic mark report

This tool generates report(s) with the informations about a geodetic landmarks automatically from the "reference_point_p" layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_mark.jpg" alt="Geodetic mark report"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-pointsfromtext"></a>

### Points from Deed Description

Performs the reconstitution of a Deed Description using Regular Expressions (RegEx).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_pointsFromText.jpg" alt="Points from Deed Description"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-descriptivetable"></a>

### Synthetic deed description

This tool generates the Vertices and Sides Descriptive Table, also known as Synthetic Deed Description, based on the attributes, sequence and code, in the point layer's attribute table.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_descriptive_table.jpg" alt="Synthetic deed description"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-createtopogeo"></a>

### TopoGeo - Create Demo

This tool creates a new GeoPackage file based on the simplified <b>TopoGeo Demo</b> template.<p><br>The generated database contains the minimum set of layers required to use the automated documentation tools available in the <b>LFTools</b> plugin, such as the generation of Survey Descriptions and other technical documents.<br></p><h3>Generated layers</h3><br><ul><br><li><code>limit_point_p</code></li><br><li><code>boundary_element_l</code></li><br><li><code>property_area_a</code></li><br><li><code>reference_point_p</code> — optional</li><br></ul><br><h3>Important notes</h3><p><br><b>1.</b> The <code>reference_point_p</code> layer is used exclusively to generate the <b>Geodetic mark report</b>.<br></p><p><br><b>2.</b> For the LFTools documentation tools to work correctly, the Coordinate Reference System (CRS) of the database <b>must be Geographic</b>.<br></p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_createTopoGeo.jpg" alt="TopoGeo - Create Demo"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-validatetopology"></a>

### Validate topology

This tool performs a series of topological validations to ensure the correct generation of survey plans and deed description based on GeoOne's <b>TopoGeo</b> and <b>GeoRural</b> models.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_validation.jpg" alt="Validate topology"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-drones"></a>

## Drones

<a name="en-tool-copyselectedphotos"></a>

### Copy selected files

This tool makes it possible to copy or move files to a new folder from a point layer with file paths.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_copySelectedFiles.jpg" alt="Copy selected files"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-exporttodji_kml"></a>

### Export Flight Area to DJI KML

Exports polygon features to a simplified KML compatible with DJI flight controllers.<br>Multipart geometries are reduced to the first polygon part, interior rings are removed, and the output is automatically transformed to WGS84 (EPSG:4326).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_exportDJI_KML.jpg" alt="Export Flight Area to DJI KML"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-creategcpfileagisoft"></a>

### Generate GCP file for Agisoft Metashape

Generate a <b>TXT file with Ground Control Points (GCP)</b> from a <b>point layer</b><br> for import into <b>Agisoft Metashape</b>.<p><br><b>Output format:</b><br><code>Name, X, Y, Z, X_error, Y_error, Z_error</code><br></p><p><br><b>Notes:</b><br></p>- <b>X</b> and <b>Y</b> coordinates are obtained from the <b>point geometry</b>.<br>- <b>Z</b> values can be obtained from a <b>field</b> or from the <b>3D geometry</b> of the layer.<br>- If no <b>Z field</b> is provided and the geometry has no <b>Z value</b>, the <b>Z coordinate</b> will be set to <b>0</b>.<br>- For best results in <b>Agisoft Metashape</b>, use <b>projected coordinate systems</b>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_createGCP_Agisoft.jpg" alt="Generate GCP file for Agisoft Metashape"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-creategcpfile"></a>

### Generate GCP file for WebODM

Generate text file with Ground Control Points (GCP) from a point layer to WebODM.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_createGCP.jpg" alt="Generate GCP file for WebODM"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-exporttocloudcompare"></a>

### Generate GCP for CloudCompare

Generate text file with Ground Control Points (GCP) from a point layer to CloudCompare.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_createGCPforCC.jpg" alt="Generate GCP for CloudCompare"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-georrefadjust"></a>

### Georeferencing Adjustment

This tool performs the georeferencing adjustment of any raster image using Ground Control Points.<br>The following types of coordinate transformation can be used:<br>◼️ <b>Translation Transformation</b>: 1 vector without adjustment / 2 or + vectors with adjustment.<br>◼️ <b>Conformal Transformation (2D Helmert)</b>: 2 vectors without adjustment / 3 or + vectors with adjustment.<br>◼️ <b>Affine Transformation</b>: 3 vectors without adjustment / 4 or + vectors with adjustment.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_georref_adjust.jpg" alt="Georeferencing Adjustment"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-joinfolders"></a>

### Join folders

This tool has the objective of joining the files from several folders in another new folder, with the possibility of <b>renaming</b> the files.<br>It is a very useful procedure for joining multiple drone images with repeated names into a single folder.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_joinFolders.jpg" alt="Join folders"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-overviewsjpeg"></a>

### Overviews with JPEG compression

This tool aims to create an Overviews file (.ovr). This algorithm has the advantage of applying a JPEG compression at each level, greatly reducing the generated file size.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_overviews.jpg" alt="Overviews with JPEG compression"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-photosbyblocks"></a>

### Photos by blocks

This tool separates drone photographs into new folders to be processed by blocks, from a layer of polygons (blocks) and from layers of geotagged photographs.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_photosByBlocks.jpg" alt="Photos by blocks"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-photoshistogrammatch"></a>

### Photos Histogram Matching

This tool performs histogram matching of the JPEG photo files of one input photo layer relative to another reference photo layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_histogram.jpg" alt="Photos Histogram Matching"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-pointcloudadjust"></a>

### Point cloud adjustment

This tool performs the horizontal and vertical adjustment of Cloud of Points in (TXT) format using LineStringZ vectors.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_point_cloud_adjust.jpg" alt="Point cloud adjustment"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-removealphaband"></a>

### Remove alpha band

This tool removes the 4th band (apha band), transfering the transparency information as "NoData" to pixels of the RGB output.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_remove_alpha.jpg" alt="Remove alpha band"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-saveasjpeg"></a>

### Save as JPEG

Exports any 8 bit RGB or RGBA raster layer as a JPEG file. Ideal for reducing the size of the output file. It performs a lossy JPEG compression that, in general, the loss of quality goes unnoticed visually.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_jpeg_tfw.jpg" alt="Save as JPEG"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-verticaladjustment"></a>

### Vertical adjustment

This tool performs the vertical adjustment of Digital Elevation Models (DEM) from Ground Control Points (GCP).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_verticalAdjustment.jpg" alt="Vertical adjustment"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-easy"></a>

## Easy

<a name="en-tool-exportascii"></a>

### Export expression as ASCII

This tool exports one or several files in standard text file (ASCII) based on an expression considering the attributes of a layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_expr_ascii.jpg" alt="Export expression as ASCII"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-getattributebylocation"></a>

### Get attribute by location

This algorithm fills in the attributes of a specific field from another layer, in such a way that the feature's centroid intercepts the corresponding feature from the other layer.<br>The source and destination fields must be indicated to fill in the attributes.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_get_attributes.jpg" alt="Get attribute by location"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-magicstyles"></a>

### Magic Styles

This tool automatically <b>applies cartographic styles</b> to your QGIS layers — as if by magic.<br>It transforms point, line, polygon and raster layers into ready-to-use visual representations for professional maps, quickly and effortlessly.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_magic_styles.jpg" alt="Magic Styles"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-measure_layers"></a>

### Measure layers

This tool calculates the line feature's lengths and polygon feature's perimeter and area in virtual fields for all vector layers.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_measure_layer.jpg" alt="Measure layers"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-selectbykeyatt"></a>

### Select by key attribute

This tool allows you to select features that share the same foreign key attribute from multiple layers based on the primary key attribute of a selected feature from another layer.<br>Note: Enter the foreign key field name if it is not the same as the primary key field name.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_selectByKey.jpg" alt="Select by key attribute"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-coord2layer"></a>

### Table to point layer

Generates a <b>point layer</b> from a coordinate table, whether it comes from a Microsoft <b>Excel</b> spreadsheet (.xls), Open Document Spreadsheet (.ods), or even attributes from another layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_coord_layer.jpg" alt="Table to point layer"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-gnss"></a>

## GNSS

<a name="en-tool-resources"></a>

### Download and install resources

Choose the geodetic grids and GNSS programs to install in the current QGIS profile. The installer checks SHA-256 hashes and selects compatible packages for your system. RTKLIB-EX 2.5.1 and RNXCMP 4.2.0 are optional. For offline use, select a local model folder under Advanced. Both magnetic models are included in LFTools. The magneticdec expression selects WMM2020 or WMM2025 by observation date.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_resources.jpg" alt="Download and install resources" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-gnssreport"></a>

### GNSS processing report

Create a standalone HTML report from a geographic .pos file. Static reports show station coordinates, UTM values and precision. Kinematic reports show the track, gaps and solution quality over time. Select VEMOS to compare survey and reference epochs, or a height model to derive heights. Keep solution.pos and static.pos together with processing/report.json to include processing details automatically.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_report.jpg" alt="GNSS processing report" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-nmea2layer"></a>

### NMEA to layer

Loads a NMEA file (protocol 0183) from GNSS receivers as a point layer.<br>Modes:<br>◼️ Kinematic - generates all tracked points with their accuracies (PDOP, HDOP and VDOP) and number of satellites.<br>◼️ Static - calculates the mean and standard deviation of the observed points, for all points or only for fixed solution points (best result).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_nmea.jpg" alt="NMEA to layer"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-pos2layer"></a>

### POS file (.pos) to layer

Load all epochs or the last point from an RTKLIB or IBGE-PPP .pos file as a 3D point layer. The attributes preserve the original coordinates, corrections, precision and solution quality. Optionally apply VEMOS and an installed height model. The geometry retains ellipsoidal height. For RTK/PPK, base station standard deviations can be included in rover precision estimates.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_pos2layer.jpg" alt="POS file (.pos) to layer"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-ppp"></a>

### Precise Point Positioning (PPP)

Determine the coordinates of a stationary GNSS receiver using RINEX observations and precise satellite orbits and clocks. RTKLIB-EX processes the session without a second receiver. Use local products or let the tool retrieve them. The output includes the epoch series (solution.pos), the static solution (static.pos), coordinates.csv and processing/report.json.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_ppp.jpg" alt="Precise Point Positioning (PPP)" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-rinexconverter"></a>

### RINEX converter

Convert receiver files to RINEX or change the RINEX version with RTKLIB-EX. The converter detects RTCM 2 and 3 and can infer the reference time when available. RNXCMP restores Hatanaka observations (.crx and .YYd), including files in GZ, Z or single-file ZIP archives.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_rinex.png" alt="RINEX converter" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-rtkcorrection"></a>

### RTK Points Correction

Applies RTK base correction using post-processed coordinates (e.g., PPP) by computing a geocentric translation vector and applying it to all rover points. Optionally propagates positional uncertainties and provides results in both geocentric and local topocentric (E, N, U) systems.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_rtk_correction.jpg" alt="RTK Points Correction"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-stopandgo"></a>

### Stop and Go

It finds the central points (vertices) of the concentrations of points surveyed by the Kinematic method (stop and go) from the processing of GNSS data.<br>Input data:<br>◼️ GNSS point layer from RTKLIB or IBGE-PPP from .pos file<br>◼️ Minimum time to survey the point in minutes<br>◼️ Tolerance in centimeters to consider the static point

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_ppk.jpg" alt="Stop and Go"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-hydrology"></a>

## Hydrology

<a name="en-tool-watersheddelineation"></a>

### Delineate watershed

Delineates the <b>upstream contributing watershed</b> from a Digital Elevation Model (DEM) and an outlet point. The point can be adjusted to the extracted drainage network or to the cell with the greatest flow accumulation within a search distance.<br><b>Processing workflow</b><br>1. Optional hydrological conditioning of the DEM with GRASS <i>r.fill.dir</i>.<br>2. D8 flow direction and flow accumulation with GRASS <i>r.watershed</i>.<br>3. Drainage extraction using a minimum contributing-area threshold.<br>4. Outlet adjustment and watershed delineation with GRASS <i>r.water.outlet</i>.<br>5. Basin vectorization and generation of the ordered drainage network inside the basin.<br><b>Outlet adjustment</b><br>&#8226; <b>Nearest drainage cell:</b> moves the point to the closest extracted drainage cell within the maximum distance. This is the recommended option when the user clicks close to a known stream.<br>&#8226; <b>Greatest flow accumulation:</b> selects, within the search distance, the cell receiving the largest upstream contribution.<br>&#8226; <b>Do not adjust:</b> uses the DEM cell containing the informed coordinate. If it is on a hillslope, the resulting basin may be very small or narrow.<br><b>Outputs</b><br>Watershed polygon and raster; original and adjusted outlet points; ordered drainage network and drainage raster inside the basin; conditioned DEM; D8 flow direction; and flow accumulation.<br><b>Important information</b><br>&#8226; The maximum adjustment distance is expressed in metres, including when the DEM uses a geographic CRS.<br>&#8226; Before running GRASS, the algorithm checks the outlet position, DEM resolution, drainage threshold and adjustment distance. Incompatible parameters are reported before any output is created.<br>&#8226; The drainage threshold controls both the density of the network and the cells available for the nearest-drainage adjustment.<br>&#8226; Check the adjusted outlet before using the basin in engineering analyses, especially near confluences.<br><b>Reference</b><br>GRASS GIS documentation: <a href="https://grass.osgeo.org/grass-stable/manuals/r.water.outlet.html"><i>r.water.outlet</i></a>, <a href="https://grass.osgeo.org/grass-stable/manuals/r.watershed.html"><i>r.watershed</i></a> and <a href="https://grass.osgeo.org/grass-stable/manuals/r.fill.dir.html"><i>r.fill.dir</i></a>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/hydro_watershed.jpg" alt="Delineate watershed"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-drainagenetwork"></a>

### Extract drainage network

Extracts a drainage network from a <b>Digital Elevation Model (DEM)</b>. The algorithm calculates D8 flow direction and flow accumulation, applies a minimum contributing-area threshold and generates raster and ordered vector drainage networks.<br><b>Processing workflow</b><br>1. Optional hydrological conditioning of the DEM with GRASS <i>r.fill.dir</i>.<br>2. D8 flow direction and flow accumulation with GRASS <i>r.watershed</i>.<br>3. Drainage extraction using a minimum contributing-area threshold.<br>4. Vectorization and stream ordering using the Strahler and Shreve methods.<br><b>Outputs</b><br>Conditioned DEM; D8 flow direction; flow accumulation; drainage raster; and ordered vector drainage network.<br><b>Important information</b><br>&#8226; Both projected and geographic CRS are accepted, but DEM elevations must be expressed in metres.<br>&#8226; The drainage threshold may be entered as number of cells, km&sup2; or hectares. A smaller threshold generates a denser network; a larger threshold retains only the main channels.<br>&#8226; For a geographic CRS, area conversions use the geodesic area of a cell at the centre of the DEM and are therefore approximate.<br>&#8226; The vector network contains Strahler and Shreve order, length, upstream area, initial and final elevation, and slope.<br><b>References</b><br>Strahler, A. N. (1957). <i>Quantitative analysis of watershed geomorphology</i>. Transactions, American Geophysical Union, 38(6), 913&ndash;920.<br>Shreve, R. L. (1966). <i>Statistical law of stream numbers</i>. Journal of Geology, 74(1), 17&ndash;37.<br>GRASS GIS documentation: <a href="https://grass.osgeo.org/grass-stable/manuals/r.fill.dir.html"><i>r.fill.dir</i></a> and <a href="https://grass.osgeo.org/grass-stable/manuals/r.watershed.html"><i>r.watershed</i></a>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/hydro_drainage.jpg" alt="Extract drainage network"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-handmodel"></a>

### HAND model

Generates the <b>Height Above Nearest Drainage (HAND)</b> model from a Digital Elevation Model (DEM). HAND is the vertical difference between each terrain cell and the first drainage cell reached downstream along its D8 flow path.<br><b>Processing workflow</b><br>1. Optional hydrological conditioning of the DEM with GRASS <i>r.fill.dir</i>.<br>2. D8 flow direction and flow accumulation with GRASS <i>r.watershed</i>.<br>3. Drainage extraction using a minimum contributing-area threshold.<br>4. HAND calculation and Strahler and Shreve stream ordering.<br><b>Outputs</b><br>Conditioned DEM; D8 flow direction; flow accumulation; drainage raster; ordered vector drainage network; and HAND raster.<br><b>Important information</b><br>&#8226; Both projected and geographic CRS are accepted, but DEM elevations must be expressed in metres.<br>&#8226; The drainage threshold may be entered as number of cells, km&sup2; or hectares. For a geographic CRS, area conversions use the geodesic area of a cell at the centre of the DEM and are therefore approximate.<br>&#8226; Flow paths leaving the valid DEM before reaching the extracted drainage can remain as NoData, use the outlet-cell elevation, or use a fixed reference level, such as mean sea level.<br>&#8226; HAND is a terrain descriptor. By itself, it does not represent a hydraulic flood simulation.<br><b>References</b><br>Rennó, C. D. et al. (2008). <i>HAND, a new terrain descriptor using SRTM-DEM: Mapping terra-firme rainforest environments in Amazonia</i>. Remote Sensing of Environment, 112(9), 3469&ndash;3481. <a href="https://doi.org/10.1016/j.rse.2008.03.018">DOI: 10.1016/j.rse.2008.03.018</a>.<br>Nobre, A. D. et al. (2011). <i>Height Above the Nearest Drainage &mdash; a hydrologically relevant new terrain model</i>. Journal of Hydrology, 404(1&ndash;2), 13&ndash;29. <a href="https://doi.org/10.1016/j.jhydrol.2011.03.051">DOI: 10.1016/j.jhydrol.2011.03.051</a>.<br>GRASS GIS documentation: <a href="https://grass.osgeo.org/grass-stable/manuals/r.fill.dir.html"><i>r.fill.dir</i></a> and <a href="https://grass.osgeo.org/grass-stable/manuals/r.watershed.html"><i>r.watershed</i></a>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/hydrology_hand.jpg" alt="HAND model"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-postgis"></a>

## PostGIS

<a name="en-tool-backup"></a>

### Backup database

This tool creates a <b>backup</b> file in the "<b>.sql</b>" format for a PostgreSQL server database.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_backup.jpg" alt="Backup database"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-changeencoding"></a>

### Change SQL encoding

This tool changes the encoding type of a .sql file. A new file will be created with the user-defined encoding.<br>In some cases, this is a possible solution  to transfer data between different operating systems, for example from Windows to Linux, and vice versa.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_encoding.jpg" alt="Change SQL encoding"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-clonedb"></a>

### Clone database

This tool allows the user to clone any PostgreSQL database. From a model database, another database that has exactly the same (schema and instances) is generated with a new name defined by the operator.<br>Note: To create more than one "clone", the new database names must be filled and separated by "comma".

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_clonedb.jpg" alt="Clone database"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-deletedb"></a>

### Delete database

This tool allows you to delete / drop any PostgreSQL database.<br>Notes:<br>- To run this operation, the database must be disconnected. This means, that it must not be opened in any software (PgAdmin, QGIS, etc.).<br>- To delete more than one database, the names must be filled and separated by "comma".<br><p style="color:red;">Attention: This operation is irreversible, so be sure before running it!</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_deletedb.jpg" alt="Delete database"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-importraster"></a>

### Import raster

This tool allows you to load a raster layer into a PostGIS database.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_importraster.jpg" alt="Import raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-renamedb"></a>

### Rename database

This tool allows you to rename a PostgreSQL database.<br>Note: To run this operation, the database must be disconnected. This means, that it must not be opened in any software (PgAdmin, QGIS, etc.).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_renamedb.jpg" alt="Rename database"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-restore"></a>

### Restore database

This tool allows you to restore a database content by importing all the backup information in a ".sql" file into a PostgreSQL server.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_restore.jpg" alt="Restore database"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-quality"></a>

## Quality

<a name="en-tool-accuracy_3d"></a>

### 3D positional accuracy

This tool evaluates the <b>3D positional accuracy</b> of cartographic and geospatial products from homologous PointZ pairs.<br><br><b>Outputs:</b><br>1. Discrepancies in X, Y and Z, including the horizontal resultant (XY) and spatial resultant (XYZ).<br>2. ASPRS-oriented accuracy report with RMSE components, RMSEXY, RMSE3D, percentile-based indicators, robust statistics, normality tests, planimetric confidence ellipses, graphical analyses and PEC-PCD classification.<br><br><b>Input Requirements</b><br>- Test and reference layers must contain homologous <b>PointZ</b> points.<br>- The tool pairs each reference point with the nearest test point in planimetry.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_3d.jpg" alt="3D positional accuracy"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-accuracy_vertical"></a>

### DEM vertical positional accuracy

This tool can be used to evaluate the <b>altimetric (Z) positional accuracy</b> of a Digital Elevation Model (DEM).<br><br><b>Outputs</b><br>1. <b>Discrepancy calculations</b> in Z for the reference point.<br>2. <b>Accuracy report</b>: ASPRS-oriented vertical accuracy report containing RMSEz, percentile-based indicators, robust statistics, normality tests, graphical analysis, and PEC-PCD classification.<br><br><b>Input Requirements:</b><br>- DEM as raster layer<br>- Point layer with an altitude (Z) field

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_vertical.jpg" alt="DEM vertical positional accuracy"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-accuracy_horizontal"></a>

### Horizontal positional accuracy

This tool evaluates the <b>horizontal (2D) positional accuracy</b> of cartographic and geospatial products from discrepancy vectors.<br><br><b>Outputs</b><br>1. Discrepancies in X and Y coordinates, including the horizontal resultant (XY).<br>2. ASPRS-oriented horizontal accuracy report with RMSE components, RMSEXY, percentile-based indicators, robust statistics, normality tests, confidence ellipses, graphical analyses and PEC-PCD classification.<br><br><b>Input Requirements</b><br>- The input layer must consist of lines with two vertices.<br>- The first vertex corresponds to the test point and the second vertex corresponds to the reference point.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_horizontal.jpg" alt="Horizontal positional accuracy"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-accuracy_pc"></a>

### Point Cloud positional accuracy

This tool can be used to evaluate the <b>altimetric (Z) positional accuracy</b> of point clouds.<br><b>Elevation extraction methods</b><br>1. Nearest point in 3D distance (default).<br>2. IDW using the three nearest points in horizontal distance.<br>3. Local plane/TIN formed by three non-collinear points surrounding the checkpoint.<br><b>Outputs</b><br>1. <b>Vertical discrepancies</b> between the elevation estimated from the point cloud and the reference elevation.<br>2. <b>Accuracy report</b>: Cartographic Accuracy Standard report containing RMSE results and classification according to the PEC-PCD.<br><b>Input Requirements:</b><br>- Indexed LAS/LAZ point cloud with a valid projected CRS<br>- Point layer with an altitude (Z) field<br>The optional CRS parameter is used to define the projected calculation CRS when the reference point layer is not projected. It must match the point-cloud CRS.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_pc.jpg" alt="Point Cloud positional accuracy"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-validategeometries"></a>

### Validate Geometries

<p>This tool performs a <b>complete automated inspection</b> of individual geometries in one or more point, line, or polygon layers. This step should be completed before intraclass topological validation.</p><p><b>Checks:</b></p>▪️ Null, empty, invalid, or degenerate geometries;<br>▪️ Duplicated consecutive vertices;<br>▪️ Multipart geometries and angles below the defined tolerance;<br>▪️ Lines or polygons smaller than the defined thresholds;<br>▪️ Polygon holes smaller than the minimum allowed area.<p><b>Outputs:</b> a point layer of located errors, a complete occurrence table, and an HTML quality report.</p><p>Linear tolerances are expressed in <b>metres</b>, area thresholds in <b>square metres</b>, and angles in degrees. Geographic and projected CRS are accepted; when necessary, the tool creates an internal local metric CRS for the measurements.</p><p>Tolerances should consider the reference scale, input resolution, feature class, and intended use. Multipart, undersized, or holed geometries are not necessarily errors and should be technically reviewed.</p><p style="color:#b00020;"><b>Important:</b> the input layers are not modified or automatically corrected.</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_validate_geometries.jpg" alt="Validate Geometries"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-validateintraclasstopology"></a>

### Validate Intraclass Topology

<p>This tool performs an <b>automated intraclass topological validation</b> of one or more point, line, or polygon layers. Each layer is evaluated independently.</p><p><b>Checks:</b></p>▪️ Coincident points and duplicated geometries;<br><br>▪️ Overlapping line segments and intersections without corresponding vertices;<br><br>▪️ Dangle ends and near disconnected ends, except those located near the optional mapping boundary;<br><br>▪️ Polygon overlaps, containment, small gaps, and missing vertices along shared borders.<p><b>Outputs:</b> a point layer containing all located errors and their attributes, and an HTML quality report.</p><p>An optional single-polygon mapping area can be used to accept otherwise disconnected line ends located within the defined boundary tolerance.</p><p>Feature identifiers are obtained automatically from each layer provider's primary key. When no primary key is declared, the internal QGIS feature ID is used. Gaps receive an occurrence ID and list the adjacent polygons, but do not receive a feature ID of their own.</p><p>Linear tolerances are expressed in <b>metres</b> and area thresholds in <b>square metres</b>. Geographic and projected CRS are accepted; when necessary, the tool creates an internal local metric CRS for the validation.</p><p>Distance and area thresholds must consider the reference scale, input resolution, feature class, and intended use. Some occurrences may represent intentional spatial arrangements and must be technically reviewed.</p><p style="color:#b00020;"><b>Important:</b> validate and correct individual geometries before running this tool. Null, empty, or invalid geometries are ignored and reported in the execution summary. Input layers are not modified or automatically corrected.</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_validate_intraclass_topology.jpg" alt="Validate Intraclass Topology"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-raster"></a>

## Raster

<a name="en-tool-bandarithmetic"></a>

### Band Arithmetic

Performs an arithmetic operation on the bands of a raster. The predefined formula is used to calculate the Green Leaf Index (GLI) for a RGB raster. However you can enter your own formula.<br>Examples:<br>NDVI with RGN raster: ( b3 - b1) / (b3 + b1)<br>NDWI with RGN raster: ( b2 - b3) / (b2 + b3)<br>GLI with RGB raster: (2*b2 - b1 - b3) / (2*b2 + b1 + b3)<br>VARI with RGB raster: (b2 - b1) / (b2 + b1 - b3)<br>VIgreen with RGB raster: (b2 - b1) / (b2 + b1)<br>Obs.:<br>The operators supported are:  + , - , * , /

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_bandArithmetic.jpg" alt="Band Arithmetic"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-binarythresholding"></a>

### Binary Thresholding

Creates a binarized raster, dividing the input raster into two distinct classes from statistical data (lower and upper threshold) from area or point samples. Optionally, minimum and maximum threshold values can also be set.<br>A class matches the values within the range of thresholds, where the value 1 (true) is returned. The other class corresponds to values outside the range, returning the value 0 (false).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_thresholding.jpg" alt="Binary Thresholding"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-createholesinraster"></a>

### Create holes in raster

Creates holes in Raster by defining "no data" pixels (transparent) from the Polygon Layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_create_holes.jpg" alt="Create holes in raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-definenullcell"></a>

### Define null cells

Cells of a raster with values outside the interval (minimum and maximum) are defined as null value.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_define_null_px.jpg" alt="Define null cells"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-getpointvalue"></a>

### Estimate point value from Raster

This tool estimates the value of the points from Raster, making the proper interpolation of the nearest pixels (cells).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_getpointvalue.jpg" alt="Estimate point value from Raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-extractrasterband"></a>

### Extract raster band

Extracts a difined band of a raster (for multiband rasters).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_extract_band.jpg" alt="Extract raster band"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-fillrasterwithpatches"></a>

### Fill with patches

Fills Raster null pixels (no data) with data obtained from other smaller raster layers (Patches).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_fill_holes.jpg" alt="Fill with patches"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-histogrammatching"></a>

### Histogram matching

This tool matches the histogram of a raster layer in relation to another reference raster layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_histogrammatching.jpg" alt="Histogram matching"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-compressjpeg"></a>

### JPEG compression

JPEG compression is a lossy method to reduce the raster file size (about to 10%). The compression level can be adjusted, allowing a selectable tradeoff between storage size and image quality.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_jpeg_compress.jpg" alt="JPEG compression"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-loadrasterbylocation"></a>

### Load raster by location

Loads a set of raster files that intersect the geometries of an input vector layer.<br>Optionally, it is possible to copy the selected rasters and paste them in another folder.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_loadByLocation.jpg" alt="Load raster by location"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-mosaicraster"></a>

### Mosaic raster

Creates raster mosaic: a combination or merge of two or more images.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_mosaic.jpg" alt="Mosaic raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-inventoryraster"></a>

### Raster data inventory

Creates a vector layer with the inventory of raster files in a folder. The geometry type of the features of this layer can be Polygon (bounding box) or Point (centroid).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_inventory.jpg" alt="Raster data inventory"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-rescaleto8bits"></a>

### Rescale to 8 bit

Rescales the values of the raster pixels with radiometric resolution of 16 bits (or even 8 bits or float) to exactly the range of 0 to 255, creating a new raster with 8 bits (byte) of radiometric resolution.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_histogram.jpg" alt="Rescale to 8 bit"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-bands2rgb"></a>

### RGB composite

Combine three image bands into one picture by display each band as either Red, Green or Blue.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_rgb.jpg" alt="RGB composite"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-rgb2hsv"></a>

### RGB to HSV

Converts the red, green, and blue values of an RGB image to Hue (H), Saturation (S), and Value (V) images.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_rgb2hsv.jpg" alt="RGB to HSV"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-splitraster"></a>

### Split raster

Splits a raster dataset into smaller pieces, by horizontal and vertical tiles.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_split.jpg" alt="Split raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-supervisedclassification"></a>

### Supervised classification

Performs the supervised classification of a raster layer with two or more bands.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_classification.jpg" alt="Supervised classification"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-zonalstatistics"></a>

### Zonal Statistics

This algorithm calculates statistics for the bands of a raster layer, categorized by zones defined in a polygon type vector layer.<br>The values of the raster cells where the pixel center is exactly inside the polygon are considered in the statistics.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_zonalstatistics.jpg" alt="Zonal Statistics"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-reambulation"></a>

## Reambulation

<a name="en-tool-kmlphotos"></a>

### KML with photos

Creates a KML file embedding in that single file all photographs in base64 textual format to be viewed in Google Earth.<br>Images are resized to a new size corresponding to the image's largest side.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/reamb_kml_photos.jpg" alt="KML with photos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-importphotos"></a>

### Photos with geotag

Imports geotagged photos (JPEG, TIFF and DNG) into a 3D point layer. Uses EXIF or XMP coordinates and can include drone and camera orientation, field of view (FOV), exposure and RTK positioning information. Optionally estimates azimuth from the trajectory.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/reamb_geotag.jpg" alt="Photos with geotag"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-resizephotos"></a>

### Resize photos

The largest width or height value of the original image is resized to the user-defined value. The short side is scaled proportionately.<br>Note: The metadata is preserved.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/reamb_resize_photo.jpg" alt="Resize photos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-relief"></a>

## Relief

<a name="en-tool-consistentdtm"></a>

### Consistent DTM (DTM ≤ DSM)

Creates a consistent DTM on the input DTM grid.<br>For each cell with valid DTM and DSM values, output = min(DTM, DSM).<br>If either value is NoData, the output is NoData.<br>The DSM is resampled/reprojected to the DTM grid when necessary.<br>This constraint does not reconstruct the true ground surface or correct differences in vertical reference.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_consistent_dtm.jpg" alt="Consistent DTM (DTM ≤ DSM)"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-demdifference"></a>

### DEM difference

This tool performs the difference between two Digital Elevation Models (DEM).<br>Minuend is the raster from which elevations are subtracted.<br>Subtrahend is the raster whose elevations are subtracted.<br>The selected reference grid determines the output extent, resolution and CRS.<br>The other raster is resampled to this grid, and cells without valid values in both models become NoData.<br>Optionally, multiply the result by -1.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_difference.jpg" alt="DEM difference"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-demdownloader"></a>

### DEM Downloader

A tool that streamlines the download of Digital Elevation Models (DEMs), allowing the user to define the area of interest directly in QGIS. It supports access to FABDEM and other modern DEMs, automatically generating the exact clipped extent for immediate use in your projects. GEM-15 provides DTM, single-band DSM and original multiband DSM at 15 m in a local UTM CRS (EGM96 heights).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_download.jpg" alt="DEM Downloader"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-demfilter"></a>

### DEM filter

This tool applies the filtering technique in the Raster pixel by pixel, based on the gray level values of neighboring pixels.<br>The filtering process is done using matrices called masks (or kernel), which are applied to the image.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_demfilter.jpg" alt="DEM filter"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-dem2txt"></a>

### DEM to Text

This tool exports a Digital Elevation Model (DEM) as a text file (txt) for later transformation into a point cloud.<br>Optionally, the associated Orthomosaic RGB colors can be taken to the text file.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_dem2txt.jpg" alt="DEM to Text"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-spotelevation"></a>

### Generate Spot Elevations

This tool generates a layer of points with <b>Spot Elevations</b> from a <b>Digital Terrain Model</b> and a vector layer of <b>contour lines</b>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_spot_elevation.jpg" alt="Generate Spot Elevations"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-setzfromdem"></a>

### Set Z coordinate from DEM

This tool replaces the Z coordinates of an existing layer with the value of the nearest cell from a Digital Elevation Model (DEM).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_defineZ.jpg" alt="Set Z coordinate from DEM"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-thematicslope"></a>

### Thematic slope

This tool calculates terrain slope from a DEM using GDAL. If the input DEM is in a geographic CRS, it is automatically reprojected to the selected projected CRS before slope calculation. The output raster is generated according to the selected thematic classification: FAO, USDA/NRCS and Embrapa styles use slope in percentage (%), while the CAR / Brazilian Forest Code style uses slope in degrees (°).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_thematicslope.jpg" alt="Thematic slope"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-spatial-statistics"></a>

## Spatial Statistics

<a name="en-tool-centraltendency"></a>

### Central Tendency

This tool returns the central tendency point(s) for clustering points of entry points.<br>The following statistics can be obtained by grouping:<br>◼️ <b>Mean Center</b>: calculation of the average in X and Y<br>◼️ <b>Median Center</b>: calculation of the median in X and Y (less influenced by outliers)<br>◼️ <b>Central Feature</b>: identification of the central feature (smallest Euclidean distance)<br>Note: Layer in a projected SRC gets more accurate results.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_central_tendency.jpg" alt="Central Tendency"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-confidenceellipse"></a>

### Confidence ellipses

Creates ellipses based on the covariance matrix to summarize the spatial characteristics of point type geographic features: central tendency, dispersion, and directional trends.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_ellipses.jpg" alt="Confidence ellipses"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-randomdist"></a>

### Gaussian random points

Generate gaussian (normal) random points in 2D space with a given mean position (X0, Y0), standard deviation for X and Y, and rotation angle.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_random_points.jpg" alt="Gaussian random points"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-nearestpoints"></a>

### Nearest points

Calculates the sigmax, sigmay and sigmaz precisions (when available) of the closest points to each reference point considering a maximum distance or a minimum number of closest points.<br>Output: Multipoint layer with positional accuracies in meters and other statistics.<br>1) Max distance: get all points within the distance.<br>2) Minimum quantity: get all the closest points, regardless of the maximum distance.<br>3) Maximum distance and minimum quantity: get only the closest points that are within the maximum distance.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_nearestPoints.jpg" alt="Nearest points"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-standarddistance"></a>

### Standard Distance

Measures the degree to which features are concentrated or dispersed around the geometric mean center.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_standard_distance.jpg" alt="Standard Distance"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-survey"></a>

## Survey

<a name="en-tool-azimuthdistance"></a>

### Azimuth and distance

Generates <b>point and line layers</b> from origin coordinates, horizontal distances and azimuths or quadrant bearings. Vertex codes are optional; when omitted, vertices are numbered sequentially. For closed traverses, the Bowditch method compensates the misclosure and reports quality indicators in the log.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_azimuth_distance.jpg" alt="Azimuth and distance"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-planimetry"></a>

### Closed polygonal

Calculates the adjusted coordinates from angles and horizontal distances of a Closed Polygonal.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_closed_polygonal.jpg" alt="Closed polygonal"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-coordtransf2D"></a>

### Coordinate transformation 2D

This tool performs the following types of coordinate transformation:<br>◼️ <b>Translation Transformation</b>: 1 vector without adjustment / 2 or + vectors with adjustment.<br>◼️ <b>Conformal Transformation (2D Helmert)</b>: 2 vectors without adjustment / 3 or + vectors with adjustment.<br>◼️ <b>Affine Transformation</b>: 3 vectors without adjustment / 4 or + vectors with adjustment.<br>With this tool it is possible to perform correctly the georeferencing of vector files in QGIS.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_helmert2D.jpg" alt="Coordinate transformation 2D"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-estimate3dcoord"></a>

### Estimate 3D coordinates

This tool calculates the coordinates (X, Y, Z) of a point from azimuth and zenith angle measurements observed from two or more stations with known coordinates using the Foward Intersection Method adjusted by the Minimum Distances.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_3D_coord.jpg" alt="Estimate 3D coordinates"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-localtangentplane"></a>

### Local Geodetic System transform

This algorithm transforms coordinates between the following reference systems:<br>- geodetic <b>(λ, ϕ, h)</b>;<br>- geocentric or ECEF <b>(X, Y, Z)</b>; and<br>- topocentric in a local tangent plane <b>(E, N, U)</b>.<br>Default values for origin coordinates can be applied to Recife / Brazil.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_LTP.jpg" alt="Local Geodetic System transform"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-traverseadjustment"></a>

### Traverse adjustment

This algorithm performs the traverse adjustments of a framed polygonal by least squares method, where  the distances, angles, and directions observations are adjusted simultaneously, providing the most probable values for the given data set.  Futhermore, the observations can be rigorously weighted based on their estimated errors and adjusted accordingly.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_traverse.jpg" alt="Traverse adjustment"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-vector"></a>

## Vector

<a name="en-tool-calculatepolygonangles"></a>

### Calculate polygon angles

This algorithm calculates the inner and outer angles of the polygon vertices of a layer. The output layer corresponds to the points with the calculated angles stored in the respective attributes.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_polygon_angles.jpg" alt="Calculate polygon angles"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-connectlayers"></a>

### Connect layers

Creates new vertices into polygons to ensure perfect connectivity (topology) between two layers.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_connectLayers.jpg" alt="Connect layers"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-crosssections"></a>

### Cross Sections

Generates cross sections from a line-type layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_cross_sections.jpg" alt="Cross Sections"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-extendlines"></a>

### Extend lines

Extends lines at their <b>start</b> and/or <b>end</b> points.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_extend_lines.jpg" alt="Extend lines"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-importcad"></a>

### Import CAD

Imports a CAD drawing (DXF or DWG) into a GeoPackage, automatically detecting the coordinate reference system and drawing units when possible. The entities are organized into points, lines, polygons and texts and loaded in a group with adapted symbology. For DWG versions not supported by GDAL/OGR, the tool can optionally use an installed ODA File Converter as a fallback.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/Vect_ImportCAD.jpg" alt="Import CAD"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-lightgeometrycleanup"></a>

### Light Geometry Cleanup

This tool performs a light geometric cleanup directly on the input layer.<br><br>It:<br>- removes features with null or empty geometries directly from the original layer;<br>- records the deleted feature IDs in the processing log;<br>- exports the attributes of removed features to a no-geometry table;<br>- removes duplicate vertices for line and polygon features.<br><br>Note: Invalid geometries are not fixed or deleted by this tool.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_geometry_cleanup.jpg" alt="Light Geometry Cleanup"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-linesequence"></a>

### Line sequence

This tool assigns a sequential value to connected line features based on their topological order. It is ideal for mapping drainage networks, road segments, pipelines, irrigation systems, or any linear vector structure where directional order matters. Users can define the sequence direction (forward, reverse, or both), group by an attribute field, and set a spatial tolerance for node connection. The result is written directly to the layer in custom fields.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_line_sequence.jpg" alt="Line sequence"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-linestopolygon"></a>

### Lines to polygon

This tool generates a polygon layer from a connected line layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_lines2polygon.jpg" alt="Lines to polygon"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-directionalmerge"></a>

### Merge lines in direction

This algorithm merges lines that share a starting or ending XY point and have compatible directions, within an angular tolerance from 0 to 90 degrees (inclusive). <p>Attributes:</p><ul><li>1 - merge only lines with identical attributes;</li><li>2 - keep the attributes of the longest original line part in each merged chain.</li></ul><p>Null, empty and degenerate parts are skipped with a warning. Closed lines are preserved. There is no distance-based snapping.</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_directional_merge.jpg" alt="Merge lines in direction"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-overlapping"></a>

### Overlapping polygons

Identifies the overlap between features of a polygon type layer.<br>The optional unique identifier field is used to populate ID1 and ID2 in the output. If no field is selected, the internal QGIS feature ID is used.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_overlapping.jpg" alt="Overlapping polygons"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-pointstopolygon"></a>

### Points to polygon

This tool generates a polygon layer from a point layer and its filled order (sequence) attributes.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_point2polygon.jpg" alt="Points to polygon"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-reprojectgpkg"></a>

### Reproject GeoPackage

This tool allows for the automatic conversion and reprojection of all vector layers present in a GeoPackage (.GPKG) file to a new Coordinate Reference System (CRS) defined by the user. The tool simplifies working with multiple layers while maintaining the integrity of the vector data by reprojecting them in batch.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_reprojectGPKG.jpg" alt="Reproject GeoPackage"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-reversevertexorder"></a>

### Reverse vertex order

Inverts vertex order for polygons and lines.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_reverse_vertex_sequence.jpg" alt="Reverse vertex order"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-sequencepoints"></a>

### Sequence points

This script fills a certain attribute of the features of a layer of points according to its sequence in relation to the polygon of another layer.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_sequence_points.jpg" alt="Sequence points"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-group-vr-360"></a>

## VR 360°

<a name="en-tool-cubemap2equiretangular"></a>

### Cubemap to Equirectangular

Rebuilds a 360° equirectangular image from the six faces of a cubemap.<br>The tool reads the face images (+X, −X, +Y, −Y, +Z, −Z), recomposes the panorama, and produces a new image in standard equirectangular format.<br>Useful for returning to 360° format after editing, anonymization, or adding information directly on the cube faces.<br>When available, EXIF metadata from the original image can be reapplied to preserve GPS data and compatibility with 360° viewers.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vr360_cube_eq.jpg" alt="Cubemap to Equirectangular"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-equiretangular2cubemap"></a>

### Equirectangular to Cubemap

Converts a 360° image in equirectangular format into six images corresponding to the faces of a cube (cubemap).<br>The tool automatically creates a folder next to the original file and saves the faces using the original filename plus the face suffix (+X, −X, +Y, −Y, +Z, −Z).<br>These images can be opened in external editors for tasks such as anonymization, blurring, fixing artifacts near the poles, or inserting additional information.<br>The face resolution can be defined by the user, allowing a balance between performance and visual quality.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vr360_eq_cube.jpg" alt="Equirectangular to Cubemap"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="en-tool-extractperspectiveview"></a>

### Extract Perspective View

Extracts a perspective (pinhole) image from a 360° equirectangular image, simulating the framing of a conventional camera oriented toward a specified viewing direction.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vr360_extract_perspective.jpg" alt="Extract Perspective View"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-agrimensura"></a>

## Agrimensura

<a name="pt-tool-azimuthdistance"></a>

### Azimute e distância

Gera camadas de <b>pontos e linhas</b> a partir das coordenadas iniciais, distâncias horizontais e azimutes ou rumos. Os códigos dos vértices são opcionais; quando omitidos, utiliza-se a sequência numérica. Para poligonais fechadas, compensa o erro de fechamento pelo método de Bowditch e apresenta os indicadores de qualidade no log.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_azimuth_distance.jpg" alt="Azimute e distância"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-estimate3dcoord"></a>

### Estimar coordenadas 3D

Esta ferramenta calcula as coordenadas (X,Y,Z) de um ponto a partir de medições de azimute e ângulo zenital observados de duas ou mais estações de coordenadas conhecidas utilizando o Método de Interseção à Vante ajustado pelas Distâncias Mínimas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_3D_coord.jpg" alt="Estimar coordenadas 3D"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-traverseadjustment"></a>

### Poligonal enquadrada

Este algoritmo realiza o ajustamento de poligonal enquadrada pelo método dos mínimos quadrados, onde as observações de distâncias, ângulos e direções são ajustadas simultaneamente, fornecendo os valores mais prováveis para o conjunto de dados. Além disso, as observações podem ser rigorosamente ponderadas considerando os erros estimados e ajustados.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_traverse.jpg" alt="Poligonal enquadrada"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-planimetry"></a>

### Poligonal fechada

Cálculo das coordenadas ajustadas a partir de medições de ângulos e distâncias de uma poligonal fechada.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_closed_polygonal.jpg" alt="Poligonal fechada"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-coordtransf2D"></a>

### Transformação de coordenadas 2D

Esta ferramenta realiza os seguintes tipos de transformação de coordenadas:<br>◼️	<b>Transformação de Translação</b>: 1 vetor sem ajustamento / 2 ou + vetores com ajustamento.<br>◼️	<b>Transformação Conforme (Helmert 2D)</b>: 2 vetores sem ajustamento / 3 ou + vetores com ajustamento.<br>◼️	<b>Transformação Afim</b>: 3 vetores sem ajustamento / 4 ou + vetores com ajustamento.<br>Com esta ferramenta é possível realizar o correto georreferenciamento de arquivos vetoriais no QGIS.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_helmert2D.jpg" alt="Transformação de coordenadas 2D"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-localtangentplane"></a>

### Transformação para SGL

Este algoritmo transforma coordenadas entre os seguintes sistemas de referência:<br>- Geodésico <b>(λ, ϕ, h)</b><br>- Geocêntrico ou ECEF <b>(X, Y, Z)</b>;<br>- Topocêntrico <b>(E, N, U)</b>.<br>Default: coordenadas de origem para Recife-PE, Brasil.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/survey_LTP.jpg" alt="Transformação para SGL"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-cadastro"></a>

## Cadastro

<a name="pt-tool-connectpolygons"></a>

### Conectar polígonos

Esta ferramenta corrige a conectividade entre lotes ou outras feições poligonais adjacentes, aderindo vértices e segmentos dentro de uma tolerância definida.<br>A aderência utiliza internamente o algoritmo nativo "Aderir geometrias à camada" do QGIS. O diferencial desta ferramenta é acrescentar controles de segurança e auditoria especificamente voltados ao tratamento de dados cadastrais.<br>Obs.: Esta ferramenta não remove feições nem corrige outros problemas topológicos, como sobreposições, pequenos polígonos, geometrias duplicadas ou geometrias nulas. Esses problemas devem ser tratados por ferramentas específicas de limpeza geométrica e controle de qualidade.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_connectFeatures.jpg" alt="Conectar polígonos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-splitpolygon"></a>

### Dividir polígono

Divide um polígono conforme a direção de uma linha de referência, utilizando partes iguais, uma área desejada ou um percentual. A posição do corte é calculada iterativamente de acordo com o método de cálculo de área selecionado. A ferramenta também suporta polígonos côncavos, com ilhas e geometrias multipartes.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_splitpolygon.jpg" alt="Dividir polígono"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-parceltopologycleanup"></a>

### Limpeza e Correção Topológica de Lotes

Esta ferramenta executa um fluxo controlado de limpeza geométrica e correção topológica para camadas de lotes.<br>O fluxo pode remover geometrias nulas ou vazias, corrigir geometrias inválidas, converter multipartes em partes simples, remover geometrias duplicadas, remover buracos, remover polígonos com áreas anormalmente pequenas, remover polígonos excessivamente estreitos (filetes), aderir coordenadas à grade, remover vértices duplicados e ajustar a conectividade entre polígonos adjacentes.<br>As feições removidas são registradas em uma tabela separada com seus atributos originais. As operações que modificaram feições ou foram bloqueadas são registradas em uma tabela de auditoria.<br>As tolerâncias lineares são sempre informadas em metros. Para SRC geográfico, a aderência à grade e a correção de conectividade são executadas em um SRC métrico local temporário e os resultados são transformados de volta para o SRC original.<br>Obs.: Correções automáticas somente são aceitas quando a geometria resultante passa pelas verificações de segurança. Problemas topológicos remanescentes devem ser revisados após o processamento.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_parcelTopologyCleanup.jpg" alt="Limpeza e Correção Topológica de Lotes"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-adjoinerline"></a>

### Linhas de Confrontantes

Gera as linhas de confrontantes das parcelas a partir dos polígonos dos lotes.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_adjoiners.jpg" alt="Linhas de Confrontantes"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-frontlotline"></a>

### Linhas de Testada

Gera as linhas de testada das parcelas a partir dos polígonos dos lotes.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_frontlotline.jpg" alt="Linhas de Testada"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-geonumbering"></a>

### Numerar geograficamente

Esta ferramenta preenche um atributo numérico seguindo um critério geográfico, por exemplo de norte para sul e oeste para leste.<br>Obs.: Este algoritmo utiliza o centroide da feição para ordenar geograficamente.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_geonumbering.jpg" alt="Numerar geograficamente"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-numberpolygonsbylines"></a>

### Numerar Polígonos por Linhas

Esta ferramenta numera polígonos de acordo com linhas diretrizes. Os polígonos interceptados por cada linha são ordenados seguindo o sentido geométrico da linha. As linhas podem opcionalmente ser ordenadas por um campo de atributo e também podem possuir um atributo que define o primeiro número de cada sequência. Se nenhum campo de primeiro número for selecionado, o usuário define um valor inicial geral e escolhe se a numeração reinicia a cada linha ou continua entre as linhas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/cadastre_numberpolygonsbylines.jpg" alt="Numerar Polígonos por Linhas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-polygonorientation"></a>

### Orientar polígonos

Esta ferramenta orienta a geometria de feições do tipo polígono no sentido horário ou antihorário, definindo o primeiro vértice mais ao norte, sul, leste ou oeste.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_orient_polygon.jpg" alt="Orientar polígonos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-cartografia"></a>

## Cartografia

<a name="pt-tool-coord2utmgrid"></a>

### Coordenadas para moldura UTM

Este algoritmo retorna o polígono correspondente à <b>moldura</b> relativa a uma escala do <b>Mapeamento Sistemático Brasileiro</b>. Esta moldura é calculada a partir das coordenadas de um <b>Ponto</b> definido pelo usuário.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_coord_utm.jpg" alt="Coordenadas para moldura UTM"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-extent2utmgrid"></a>

### Extensão para molduras UTM

Este algoritmo retorna os polígonos correspondentes às molduras relacionadas a uma escala do Mapeamento Sistemático Brasileiro para uma extensão específica definida pelo usuário.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_ext_utm.jpg" alt="Extensão para molduras UTM"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-framesfromlines"></a>

### Molduras a partir de linhas

Esta ferramenta gera molduras na direção de linhas, dada as medidas de distância longitudinal, distância transversal e percentual de sobreposição entre os quadros.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_lines_frames.jpg" alt="Molduras a partir de linhas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-inom2utmgrid"></a>

### Nome para moldura UTM

Este algoritmo retorna o polígono correspondente à <b>moldura</b> relativa a uma escala do <b>Mapeamento Sistemático Brasileiro</b>. Esta moldura é calculada a partir do Índice de Nomenclatura <b>INOM</b> ou Mapa Índice <b>MI</b> válido, que deve ser dado pelo usuário.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/grid_inom_utm.jpg" alt="Nome para moldura UTM"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-documentos"></a>

## Documentos

<a name="pt-tool-descriptivememorial"></a>

### Memorial descritivo

Elaboração de Memorial Descritivo a partir de camadas vetorias que definem uma propriedade.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_descriptive_memorial.jpg" alt="Memorial descritivo"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-descriptivetable"></a>

### Memorial sintético

Esta ferramenta gera a Tabela Descriva de Vértices e Lados, também conhecida como Memorial Descritivo Sintético, a partir de uma camada de pontos com os atributos de código e ordem (sequência) dos pontos.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_descriptive_table.jpg" alt="Memorial sintético"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-surveymarkdoc"></a>

### Monografia de marco geodésico

Esta ferramenta gera monografia(s) de marcos geodésicos de forma automática a partir da camada "reference_point_p".

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_mark.jpg" alt="Monografia de marco geodésico"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-areaperimeter"></a>

### Planilha de área e perímetro

Esta gera o Relatório de Cálculo Analítico de Área, Azimutes, Lados, Coordenadas Planas e Geodésicas de um Imóvel.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_analytical_results.jpg" alt="Planilha de área e perímetro"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-pointsfromtext"></a>

### Reconstituição de Memorial

Realiza a reconstituição de Memorial descritivo utilizando Expressões Regulares (RegEx).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_pointsFromText.jpg" alt="Reconstituição de Memorial"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-createtopogeo"></a>

### TopoGeo - Criar Demo

Esta ferramenta cria um novo arquivo GeoPackage a partir do modelo simplificado <b>TopoGeo Demo</b>.<p><br>O banco de dados gerado contém o conjunto mínimo de camadas necessário para utilizar as ferramentas de documentação automatizada disponíveis no plugin <b>LFTools</b>, como a geração do Memorial Descritivo e de outras peças técnicas.<br></p><h3>Camadas geradas</h3><br><ul><br><li><code>limit_point_p</code></li><br><li><code>boundary_element_l</code></li><br><li><code>property_area_a</code></li><br><li><code>reference_point_p</code> — opcional</li><br></ul><br><h3>Observações importantes</h3><p><br><b>1.</b> A camada <code>reference_point_p</code> é utilizada exclusivamente para a geração da <b>Monografia do Marco Geodésico</b>.<br></p><p><br><b>2.</b> Para que as ferramentas de documentação do LFTools funcionem corretamente, o Sistema de Referência de Coordenadas (SRC) do banco de dados <b>deve ser Geográfico</b>.<br></p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_createTopoGeo.jpg" alt="TopoGeo - Criar Demo"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-validatetopology"></a>

### Validar topologia

Esta ferramenta executa uma série de validações topológicas para garantir a correta geração de plantas topográficas e memoriais descritivos baseado nos modelos <b>TopoGeo</b> e <b>GeoRural</b> da GeoOne.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/doc_validation.jpg" alt="Validar topologia"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-drones"></a>

## Drones

<a name="pt-tool-pointcloudadjust"></a>

### Ajuste de Nuvem de Pontos

Esta ferramenta realiza o ajuste horizontal e vertical de Nuvem de Pontos no formato (TXT) utilizando vetores do tipo LineStringZ.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_point_cloud_adjust.jpg" alt="Ajuste de Nuvem de Pontos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-georrefadjust"></a>

### Ajuste do Georreferenciamento

Esta ferramenta realiza o ajuste do georreferenciamento de qualquer imagem raster utilizando Pontos de Controle no Terreno.<br>Os seguintes tipos de transformação de coordenadas podem ser utilizados:<br>◼️	<b>Transformação de Translação</b>: 1 vetor sem ajustamento / 2 ou + vetores com ajustamento.<br>◼️	<b>Transformação Conforme (Helmert 2D)</b>: 2 vetores sem ajustamento / 3 ou + vetores com ajustamento.<br>◼️	<b>Transformação Afim</b>: 3 vetores sem ajustamento / 4 ou + vetores com ajustamento.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_georref_adjust.jpg" alt="Ajuste do Georreferenciamento"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-verticaladjustment"></a>

### Ajuste Vertical

Esta ferramenta realiza o ajuste vertical de Modelos Digitais de Elevação (MDE) a partir de Pontos de Controle no Terreno (GCP).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_verticalAdjustment.jpg" alt="Ajuste Vertical"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-photoshistogrammatch"></a>

### Casar histogramas de fotos

Esta ferramenta realiza o casamento do histograma dos arquivos de fotos JPEG de uma camada de fotografias de entrada em relação a outra camada de fotografias de referência.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_histogram.jpg" alt="Casar histogramas de fotos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-copyselectedphotos"></a>

### Copiar arquivos selecionados

Esta ferramenta possibilita copiar ou mover arquivos para uma nova pasta a partir de uma camada de pontos com os caminhos dos arquivos.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_copySelectedFiles.jpg" alt="Copiar arquivos selecionados"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-exporttodji_kml"></a>

### Exportar área de voo para KML da DJI

Exporta feições poligonais para um KML simplificado compatível com controles de voo da DJI.<br>Geometrias multipartes são reduzidas à primeira parte do polígono, anéis internos são removidos e a saída é automaticamente transformada para WGS84 (EPSG:4326).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_exportDJI_KML.jpg" alt="Exportar área de voo para KML da DJI"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-photosbyblocks"></a>

### Fotos por blocos

Esta ferramenta separa fotografias de drones em novas pastas para serem processadas por blocos, a partir de uma camada de polígonos (blocos) e da camadas de fotografias com geotag.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_photosByBlocks.jpg" alt="Fotos por blocos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-creategcpfileagisoft"></a>

### Gerar arquivo de GCP para Agisoft Metashape

Gera um <b>arquivo TXT com Pontos de Controle no Terreno (GCP)</b> a partir de uma <b>camada de pontos</b><br> para importação no <b>Agisoft Metashape</b>.<br><p><br><b>Formato de saída:</b><br><code>Name, X, Y, Z, X_error, Y_error, Z_error</code><br></p><p><br><b>Observações:</b><br></p>- As coordenadas <b>X</b> e <b>Y</b> são obtidas da <b>geometria do ponto</b>.<br>- O valor de <b>Z</b> pode ser obtido a partir de um <b>campo</b> ou da <b>geometria 3D</b> da camada.<br>- Se nenhum <b>campo Z</b> for fornecido e a geometria não possuir <b>valor Z</b>, a <b>coordenada Z</b> será definida como <b>0</b>.<br>- Para melhores resultados no <b>Agisoft Metashape</b>, utilize <b>sistemas de coordenadas projetados</b>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_createGCP_Agisoft.jpg" alt="Gerar arquivo de GCP para Agisoft Metashape"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-exporttocloudcompare"></a>

### Gerar arquivo de GCP para o CloudCompare

Gera arquivo texto com Pontos de Controle no Terreno (GCP) a partir de uma camada de pontos para o CloudCompare.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_createGCPforCC.jpg" alt="Gerar arquivo de GCP para o CloudCompare"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-creategcpfile"></a>

### Gerar arquivo de GCP para o WebODM

Gera arquivo texto com Pontos de Controle no Terreno (GCP) a partir de uma camada de pontos para ser carregado no WebODM.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_createGCP.jpg" alt="Gerar arquivo de GCP para o WebODM"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-joinfolders"></a>

### Juntar pastas

Esta ferramenta tem o objetivo de juntar os arquivos de várias pastas em uma outra nova pasta, com a possibilidade de <b>renomear</b> os arquivos.<br>É um procedimento muito útil para juntar várias imagens de drone com nomes repetidos em uma única pasta.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/drone_joinFolders.jpg" alt="Juntar pastas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-overviewsjpeg"></a>

### Pirâmides com Compressão JPEG

Esta ferramenta tem como objetivo criar um arquivo .ovr, correspondente às Overviews (ou pirâmides, em português). Este algoritmo tem a vantagem de aplicar uma compressão JPEG em cada nível, reduzindo bastante o tamanho do arquivo gerado.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_overviews.jpg" alt="Pirâmides com Compressão JPEG"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-removealphaband"></a>

### Remover banda alfa

Esta ferramenta remove a 4ª banda (banda alfa), transferindo a informação de transparência como "Sem Valor" para os pixels da imagem RGB de saída.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_remove_alpha.jpg" alt="Remover banda alfa"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-saveasjpeg"></a>

### Salvar como JPEG

Exporta qualquer camada raster RGB ou RGBA de 8 bits como um arquivo JPEG. Ideal para reduzir o tamanho do arquivo de saída. Realiza a compressão JPEG com uma pequena perda de qualidade que, em geral, passa despercebida visualmente.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_jpeg_tfw.jpg" alt="Salvar como JPEG"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-estatistica-espacial"></a>

## Estatística Espacial

<a name="pt-tool-standarddistance"></a>

### Distância padrão

Mede o grau em que as feições estão concentradas ou dispersas em torno do centro médio geométrico.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_standard_distance.jpg" alt="Distância padrão"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-confidenceellipse"></a>

### Elipses de confiança

Cria elipses a partir da matriz variância-covariância para resumir as características espaciais de feções geográficas do tipo ponto: tendência central, dispersão e tendências direcionais.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_ellipses.jpg" alt="Elipses de confiança"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-randomdist"></a>

### Pontos aleatórios gaussiano

Gera pontos aleatórios no espaço 2D a partir de um ponto central (X0, Y0), desvios-padrões para X e Y, e ângulo de rotação.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_random_points.jpg" alt="Pontos aleatórios gaussiano"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-nearestpoints"></a>

### Pontos mais próximos

Calcula as precisões sigmax, sigmay e sigmaz (quando existir) dos pontos mais próximos de cada ponto de referência considerando uma distância máxima ou uma quantidade mínima de pontos mais próximos.<br>Saída: Camada de multipoint com precisões posicionais em metros e outras estatísticas.<br>1) Distância máxima: busca todos os pontos dentro da distância.<br>2) Quantidade mínima: busca todos os pontos mais próximos, independente de distância máxima.<br>3) Distância máxima e quantidade mínima: busca apenas os pontos mais próximos que estão dentro da distância máxima.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_nearestPoints.jpg" alt="Pontos mais próximos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-centraltendency"></a>

### Tendência central

Esta ferramenta retorna o(s) ponto(s) de tendência central para agrupamento de pontos dos pontos de entrada.<br>As seguintes estatísticas pode ser obtidas por agrupamento:<br>◼️ <b>Centro Médio</b>: cálculo da média em X e Y<br>◼️ <b>Centro Mediano</b>: cálculo da mediana em X e Y (menos influenciado por outliers)<br>◼️ <b>Feição Central</b>: identificação da feição central (menor distância euclidiana)<br>Observação: Camada em um SRC projetado obtém resultado mais acurados.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/stat_central_tendency.jpg" alt="Tendência central"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-gnss"></a>

## GNSS

<a name="pt-tool-rinexconverter"></a>

### Conversor RINEX

Converta arquivos do receptor para RINEX ou altere a versão do RINEX com o RTKLIB-EX. O conversor identifica RTCM 2 e 3 e pode obter a data e a hora de referência quando disponíveis. O RNXCMP restaura observações em formato Hatanaka (.crx e .YYd), inclusive em arquivos GZ, Z ou ZIP com um único arquivo.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_rinex.png" alt="Conversor RINEX" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-rtkcorrection"></a>

### Correção de Pontos RTK

Aplica a correção da base RTK utilizando coordenadas pós-processadas (por exemplo, PPP), por meio do cálculo de um vetor de translação geocêntrico aplicado a todos os pontos rover. Opcionalmente realiza a propagação das incertezas posicionais e fornece resultados nos sistemas geocêntrico e topocêntrico local (E, N, U).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_rtk_correction.jpg" alt="Correção de Pontos RTK"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-resources"></a>

### Download e instalação de recursos

Escolha as grades geodésicas e os programas GNSS que deseja instalar no perfil atual do QGIS. O gerenciador verifica os hashes SHA-256 e seleciona pacotes compatíveis com o sistema. RTKLIB-EX 2.5.1 e RNXCMP 4.2.0 são opcionais. Para usar modelos offline, indique uma pasta local nos parâmetros avançados. Os dois modelos magnéticos já acompanham o LFTools. A expressão magneticdec seleciona o WMM2020 ou o WMM2025 pela data da observação.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_resources.jpg" alt="Download e instalação de recursos" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-nmea2layer"></a>

### NMEA para camada

Carrega um arquivo NMEA de rastreio GNSS (protocolo 0183) como uma camada do tipo ponto.<br>Modos:<br>◼️ Cinemático - gera todos os pontos rastreados com suas precisões (PDOP, HDOP e VDOP) e número de satélites.<br>◼️ Estático - calcula a média e desvio-padrão dos pontos observados, para todos os pontos ou somente para os pontos de solução fixa (melhor resultado).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_nmea.jpg" alt="NMEA para camada"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-pos2layer"></a>

### POS para camada

Carregue todas as épocas ou o último ponto de um arquivo .pos do RTKLIB ou do IBGE-PPP em uma camada de pontos 3D. Os atributos preservam coordenadas originais, correções, precisões e qualidade da solução. Se desejar, aplique o VEMOS e um modelo altimétrico instalado. A geometria mantém a altitude geométrica. Em RTK/PPK, os desvios-padrão da base podem ser propagados para as precisões do rover.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_pos2layer.jpg" alt="POS para camada"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-ppp"></a>

### Posicionamento por Ponto Preciso (PPP)

Determine as coordenadas de um receptor GNSS estacionário com observações RINEX, órbitas e relógios precisos dos satélites. O RTKLIB-EX processa a sessão sem exigir um segundo receptor. Use produtos locais ou deixe a ferramenta baixá-los. A saída inclui a série de épocas (solution.pos), a solução estática (static.pos), coordinates.csv e processing/report.json.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_ppp.jpg" alt="Posicionamento por Ponto Preciso (PPP)" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-gnssreport"></a>

### Relatório de processamento GNSS

Gere um relatório HTML a partir de um arquivo .pos com coordenadas geográficas. O relatório estático apresenta as coordenadas geográficas e UTM da estação e suas precisões. O cinemático mostra a trajetória, as lacunas e a qualidade das soluções ao longo do tempo. Selecione o VEMOS para comparar as épocas de levantamento e de referência ou um modelo altimétrico para calcular altitudes. Mantenha solution.pos e static.pos junto à subpasta processing com o report.json para incluir os detalhes do processamento automaticamente.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_report.jpg" alt="Relatório de processamento GNSS" width="222"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-stopandgo"></a>

### Semicinemático (Stop and Go)

Encontra os pontos centrais (vértices) das concentrações de pontos levantados pelo método Semicinemático (stop and go) provenientes do processamento de dados GNSS.<br>Dados de entrada:<br>◼️ Camada do tipo ponto gerada do arquivo .pos do RTKLIB ou IBGE-PPP<br>◼️ Tempo mínimo de levantamento do ponto em minutos<br>◼️ Tolerância em centímetros para considerar o ponto estático

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/gnss_ppk.jpg" alt="Semicinemático (Stop and Go)"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-hidrologia"></a>

## Hidrologia

<a name="pt-tool-watersheddelineation"></a>

### Delimitar bacia hidrográfica

Delimita a <b>bacia hidrográfica contribuinte a montante</b> a partir de um Modelo Digital de Elevação (MDE) e de um ponto de exutório. O ponto pode ser ajustado para a rede de drenagem extraída ou para a célula de maior acumulação de fluxo dentro de uma distância de busca.<br><b>Fluxo de processamento</b><br>1. Condicionamento hidrológico opcional do MDE com o GRASS <i>r.fill.dir</i>.<br>2. Direção de fluxo D8 e acumulação de fluxo com o GRASS <i>r.watershed</i>.<br>3. Extração da drenagem pelo limiar de área mínima de contribuição.<br>4. Ajuste do exutório e delimitação da bacia com o GRASS <i>r.water.outlet</i>.<br>5. Vetorização da bacia e geração da rede de drenagem ordenada dentro da bacia.<br><b>Ajuste do exutório</b><br>&#8226; <b>Célula de drenagem mais próxima:</b> move o ponto para a célula da drenagem extraída mais próxima, dentro da distância máxima. É a opção recomendada quando o usuário clica próximo de um curso d'água conhecido.<br>&#8226; <b>Maior acumulação de fluxo:</b> seleciona, dentro da distância de busca, a célula que recebe a maior contribuição a montante.<br>&#8226; <b>Não ajustar:</b> utiliza a célula do MDE que contém a coordenada informada. Se ela estiver em uma vertente, a bacia resultante poderá ser muito pequena ou estreita.<br><b>Produtos gerados</b><br>Bacia vetorial e raster; pontos original e ajustado do exutório; rede de drenagem ordenada e drenagem raster dentro da bacia; MDE condicionado; direção de fluxo D8; e acumulação de fluxo.<br><b>Informações importantes</b><br>&#8226; A distância máxima de ajuste é informada em metros, inclusive quando o MDE utiliza SRC geográfico.<br>&#8226; Antes de executar o GRASS, o algoritmo verifica a posição do exutório, a resolução do MDE, o limiar da drenagem e a distância de ajuste. Parâmetros incompatíveis são informados antes da criação das saídas.<br>&#8226; O limiar controla tanto a densidade da drenagem quanto as células disponíveis para o ajuste pela drenagem mais próxima.<br>&#8226; Confira o exutório ajustado antes de utilizar a bacia em análises de engenharia, especialmente próximo a confluências.<br><b>Referência</b><br>Documentação do GRASS GIS: <a href="https://grass.osgeo.org/grass-stable/manuals/r.water.outlet.html"><i>r.water.outlet</i></a>, <a href="https://grass.osgeo.org/grass-stable/manuals/r.watershed.html"><i>r.watershed</i></a> e <a href="https://grass.osgeo.org/grass-stable/manuals/r.fill.dir.html"><i>r.fill.dir</i></a>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/hydro_watershed.jpg" alt="Delimitar bacia hidrográfica"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-drainagenetwork"></a>

### Extrair rede de drenagem

Extrai a rede de drenagem a partir de um <b>Modelo Digital de Elevação (MDE)</b>. O algoritmo calcula a direção de fluxo D8 e a acumulação de fluxo, aplica um limiar de área mínima de contribuição e gera a drenagem nos formatos raster e vetorial ordenado.<br><b>Fluxo de processamento</b><br>1. Condicionamento hidrológico opcional do MDE com o GRASS <i>r.fill.dir</i>.<br>2. Direção de fluxo D8 e acumulação de fluxo com o GRASS <i>r.watershed</i>.<br>3. Extração da drenagem pelo limiar de área mínima de contribuição.<br>4. Vetorização e ordenamento da rede pelos métodos de Strahler e Shreve.<br><b>Produtos gerados</b><br>MDE condicionado; direção de fluxo D8; acumulação de fluxo; drenagem raster; e rede de drenagem vetorial ordenada.<br><b>Informações importantes</b><br>&#8226; São aceitos SRC projetado e SRC geográfico, mas as altitudes do MDE devem estar expressas em metros.<br>&#8226; O limiar da drenagem pode ser informado em número de células, km&sup2; ou hectares. Um limiar menor produz uma rede mais densa; um limiar maior mantém apenas os canais principais.<br>&#8226; Em SRC geográfico, a conversão de área utiliza a área geodésica de uma célula no centro do MDE e, portanto, é aproximada.<br>&#8226; A rede vetorial contém ordem de Strahler e Shreve, comprimento, área a montante, cotas inicial e final e declividade.<br><b>Referências</b><br>Strahler, A. N. (1957). <i>Quantitative analysis of watershed geomorphology</i>. Transactions, American Geophysical Union, 38(6), 913&ndash;920.<br>Shreve, R. L. (1966). <i>Statistical law of stream numbers</i>. Journal of Geology, 74(1), 17&ndash;37.<br>Documentação do GRASS GIS: <a href="https://grass.osgeo.org/grass-stable/manuals/r.fill.dir.html"><i>r.fill.dir</i></a> e <a href="https://grass.osgeo.org/grass-stable/manuals/r.watershed.html"><i>r.watershed</i></a>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/hydro_drainage.jpg" alt="Extrair rede de drenagem"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-handmodel"></a>

### Modelo HAND

Gera o modelo <b>HAND (Height Above Nearest Drainage)</b>, ou Altura Acima da Drenagem mais Próxima, a partir de um Modelo Digital de Elevação (MDE). O HAND corresponde à diferença vertical entre cada célula do terreno e a primeira célula de drenagem alcançada a jusante pelo seu caminho de fluxo D8.<br><b>Fluxo de processamento</b><br>1. Condicionamento hidrológico opcional do MDE com o GRASS <i>r.fill.dir</i>.<br>2. Direção de fluxo D8 e acumulação de fluxo com o GRASS <i>r.watershed</i>.<br>3. Extração da drenagem pelo limiar de área mínima de contribuição.<br>4. Cálculo do HAND e ordenamento da drenagem pelos métodos de Strahler e Shreve.<br><b>Produtos gerados</b><br>MDE condicionado; direção de fluxo D8; acumulação de fluxo; drenagem raster; rede de drenagem vetorial ordenada; e raster HAND.<br><b>Informações importantes</b><br>&#8226; São aceitos SRC projetado e SRC geográfico, mas as altitudes do MDE devem estar expressas em metros.<br>&#8226; O limiar da drenagem pode ser informado em número de células, km&sup2; ou hectares. Em SRC geográfico, a conversão de área utiliza a área geodésica de uma célula no centro do MDE e, portanto, é aproximada.<br>&#8226; Caminhos de fluxo que saem do MDE válido antes de alcançar a drenagem extraída podem permanecer como NoData, utilizar a cota da célula de saída ou utilizar um nível de referência fixo, como o nível médio do mar.<br>&#8226; O HAND é um descritor do terreno. Isoladamente, ele não representa uma simulação hidráulica de inundação.<br><b>Referências</b><br>Rennó, C. D. et al. (2008). <i>HAND, a new terrain descriptor using SRTM-DEM: Mapping terra-firme rainforest environments in Amazonia</i>. Remote Sensing of Environment, 112(9), 3469&ndash;3481. <a href="https://doi.org/10.1016/j.rse.2008.03.018">DOI: 10.1016/j.rse.2008.03.018</a>.<br>Nobre, A. D. et al. (2011). <i>Height Above the Nearest Drainage &mdash; a hydrologically relevant new terrain model</i>. Journal of Hydrology, 404(1&ndash;2), 13&ndash;29. <a href="https://doi.org/10.1016/j.jhydrol.2011.03.051">DOI: 10.1016/j.jhydrol.2011.03.051</a>.<br>Documentação do GRASS GIS: <a href="https://grass.osgeo.org/grass-stable/manuals/r.fill.dir.html"><i>r.fill.dir</i></a> e <a href="https://grass.osgeo.org/grass-stable/manuals/r.watershed.html"><i>r.watershed</i></a>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/hydrology_hand.jpg" alt="Modelo HAND"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-mao-na-roda"></a>

## Mão na Roda

<a name="pt-tool-magicstyles"></a>

### Estilos Mágicos

Esta ferramenta <b>aplica estilos</b> cartográficos automáticos às suas camadas no QGIS, como um passe de mágica.<br>Transforme pontos, linhas, polígonos e rasters em representações visuais prontas para mapas profissionais — simples, rápidas e com um toque criativo.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_magic_styles.jpg" alt="Estilos Mágicos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-exportascii"></a>

### Exportar expressão como ASCII

Esta ferramenta exporta um ou vários arquivos no padrão de arquivo texto (ASCII) baseada em uma expressão considerando os atributos de uma camada.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_expr_ascii.jpg" alt="Exportar expressão como ASCII"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-measure_layers"></a>

### Medir camadas

Esta ferramenta calcula em campos virtuais os comprimentos de feições do tipo linha e o perímetro e área de feições do tipo polígono para todas as camadas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_measure_layer.jpg" alt="Medir camadas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-getattributebylocation"></a>

### Pegar atributo pela localização

Este algoritmo preenche os atributos de um campo específico a partir de outra camada, tal que o centróide da feição intercepte a feição correspondente da outra camada.<br>Os campos de origem e de destino devem ser indicadas para preenchimento dos atributos.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_get_attributes.jpg" alt="Pegar atributo pela localização"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-coord2layer"></a>

### Planilha para camada de pontos

Geração de uma camada de pontos a partir das coordenadas preenchidas em uma planilha do Excel (.xls) ou Open Document Spreadsheet (.ods), ou até mesmo, a partir dos atributos de outra camada.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_coord_layer.jpg" alt="Planilha para camada de pontos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-selectbykeyatt"></a>

### Selecionar por atributo chave

Esta ferramenta permite selecionar feições que compartilham o mesmo atributo de chave estrangeira de diversas camadas com base no atributo de chave primária de uma feição selecionada de outra camada.<br>Nota: Insira o nome do campo de chave estrangeira se não for igual ao nome do campo de chave primária.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/easy_selectByKey.jpg" alt="Selecionar por atributo chave"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-postgis"></a>

## PostGIS

<a name="pt-tool-backup"></a>

### Backup de BD

Esta ferramenta gera um arquivo de <b>backup</b> no formato "<b>.sql</b>" para um banco de dados de um servidor PostgreSQL.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_backup.jpg" alt="Backup de BD"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-clonedb"></a>

### Clonar BD

Esta ferramenta permite clonar qualquer banco PostgreSQL. A partir de um banco de dados modelo, é gerado um outro banco exatamente igual (esquema e instâncias) com um novo nome definido pelo operador.<br>Obs.: Para criação de mais de um "clone", os novos nomes dos bancos devem ser inseridos "separados por vírgula".

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_clonedb.jpg" alt="Clonar BD"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-deletedb"></a>

### Deletar BD

Esta ferramenta permite apagar (delete/drop) qualquer banco do PostgreSQL.<br>Obs.:<br>- Para realizar esta operação, é necessário que o banco esteja desconectado, ou seja, não esteja aberto em nenhum software (PgAdmin, QGIS, etc).<br>- Para deletar mais de um BD, os nomes devem ser preenchidos separados por vírgula.<br><p style="color:red;">Atenção: Esta operação é irreversível, portanto esteja seguro quando for executá-la!</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_deletedb.jpg" alt="Deletar BD"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-importraster"></a>

### Importar raster

Esta ferramenta permite carregar uma camada raster para dentro de um banco de dados PostGIS.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_importraster.jpg" alt="Importar raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-renamedb"></a>

### Renomear BD

Esta ferramenta permite renomear um banco de dados do PostgreSQL.<br>Nota: Para realizar esta operação, é necessário que o banco de dados esteja desconectado, ou seja, não esteja aberto em nenhum software (PgAdmin, QGIS, etc.).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_renamedb.jpg" alt="Renomear BD"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-restore"></a>

### Restaurar BD

Esta ferramenta permite <b>restaurar</b>, ou seja, importar um banco de dados para um servidor PostgreSQL, a partir de um arquivo de backup no formato "<b>.sql</b>".

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_restore.jpg" alt="Restaurar BD"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-changeencoding"></a>

### Trocar codificação de SQL

Esta ferramenta realiza a troca do tipo de codificação de um arquivo <b>.sql</b>. Um novo arquivo será criado com a codificação definida pelo usuário.<br>Em alguns casos, esse processo é uma possível solução para transferir dados entre diferentes sistemas operacionais, por exemplo de Window para Linux, e vice-versa.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/post_encoding.jpg" alt="Trocar codificação de SQL"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-qualidade"></a>

## Qualidade

<a name="pt-tool-accuracy_3d"></a>

### Acurácia posicional 3D

Esta ferramenta avalia a <b>acurácia posicional 3D</b> de produtos cartográficos e geoespaciais a partir de pares homólogos PointZ.<br><br><b>Saídas:</b><br>1. Discrepâncias em X, Y e Z, incluindo a resultante horizontal (XY) e a resultante espacial (XYZ).<br>2. Relatório de acurácia orientado à ASPRS com componentes de REMQ, REMQXY, REMQ3D, indicadores percentílicos, estatísticas robustas, testes de normalidade, elipses de confiança planimétricas, análises gráficas e classificação PEC-PCD.<br><br><b>Requisitos de Entrada</b><br>- As camadas de teste e referência devem conter pontos homólogos <b>PointZ</b>.<br>- A ferramenta pareia cada ponto de referência com o ponto de teste mais próximo em planimetria.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_3d.jpg" alt="Acurácia posicional 3D"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-accuracy_vertical"></a>

### Acurácia posicional altimétrica de MDE

Esta ferramenta pode ser utilizada para avaliar a acurácia posicional altimétrica (Z) de Modelos Digitais de Elevação (MDE).<br><br><b>Saídas:</b><br>1. Cálculo das discrepâncias em Z para o ponto de referência.<br>2. Relatório de acurácia vertical orientado à ASPRS contendo REMQz, indicadores baseados em percentis, estatísticas robustas, testes de normalidade, análise gráfica e classificação PEC-PCD.<br><br><b>Requisitos de Entrada:</b><br>- Raster do MDE<br>- Camada de pontos com campo de altitude (Z)

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_vertical.jpg" alt="Acurácia posicional altimétrica de MDE"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-accuracy_pc"></a>

### Acurácia posicional de Nuvem de Pontos

Esta ferramenta pode ser utilizada para avaliar a acurácia posicional altimétrica (Z) de nuvem de pontos.<br><b>Métodos de extração da altitude:</b><br>1. Ponto mais próximo em distância 3D (padrão).<br>2. IDW com os três pontos mais próximos em distância horizontal.<br>3. Plano local/TIN formado por três pontos não colineares envolvendo o checkpoint.<br><b>Saídas:</b><br>1. Discrepâncias verticais entre a altitude estimada na nuvem e a altitude de referência.<br>2. Relatório do Padrão de Exatidão Cartográfica com resultado da REMQ e classificação do PEC-PCD.<br><b>Requisitos de Entrada:</b><br>- Nuvem LAS/LAZ indexada, com SRC projetado válido<br>- Camada de pontos com campo de altitude (Z)<br>O parâmetro SRC opcional é utilizado para definir o SRC projetado dos cálculos quando a camada de pontos de referência não estiver projetada. Ele deve coincidir com o SRC da nuvem.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_pc.jpg" alt="Acurácia posicional de Nuvem de Pontos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-accuracy_horizontal"></a>

### Acurácia posicional planimétrica

Esta ferramenta avalia a <b>acurácia posicional horizontal (2D)</b> de produtos cartográficos e geoespaciais a partir de vetores de discrepância.<br><br><b>Saídas</b><br>1. Discrepâncias em X e Y, incluindo a resultante horizontal (XY).<br>2. Relatório de acurácia horizontal orientado à ASPRS com componentes de REMQ, REMQXY, indicadores percentílicos, estatísticas robustas, testes de normalidade, elipses de confiança, análises gráficas e classificação PEC-PCD.<br><br><b>Requisitos de Entrada</b><br>- A camada de entrada deve consistir em linhas com dois vértices.<br>- O primeiro vértice corresponde ao ponto de teste e o segundo vértice corresponde ao ponto de referência.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_horizontal.jpg" alt="Acurácia posicional planimétrica"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-validategeometries"></a>

### Validar Geometrias

<p>Esta ferramenta realiza uma <b>inspeção completa automatizada</b> das geometrias individuais de uma ou mais camadas de pontos, linhas ou polígonos. Essa etapa deve ser concluída antes da validação topológica intraclasse.</p><p><b>Verificações:</b></p>▪️ Geometrias nulas, vazias, inválidas ou degeneradas;<br>▪️ Vértices consecutivos duplicados;<br>▪️ Geometrias multipartes e ângulos inferiores à tolerância definida;<br>▪️ Linhas ou polígonos inferiores às dimensões mínimas definidas;<br>▪️ Buracos em polígonos inferiores à área mínima permitida.<p><b>Saídas:</b> camada pontual de erros localizados, tabela completa de ocorrências e relatório de qualidade em HTML.</p><p>As tolerâncias lineares são expressas em <b>metros</b>, os limites de área em <b>metros quadrados</b> e os ângulos em graus. São aceitos SRC geográficos e projetados; quando necessário, a ferramenta cria internamente um SRC métrico local para realizar as medições.</p><p>As tolerâncias devem considerar a escala de referência, a resolução do insumo, a classe da feição e a finalidade de utilização. Geometrias multipartes, inferiores às dimensões mínimas ou com buracos não constituem necessariamente erros e devem ser analisadas tecnicamente.</p><p style="color:#b00020;"><b>Importante:</b> as camadas de entrada não são modificadas nem corrigidas automaticamente.</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_validate_geometries.jpg" alt="Validar Geometrias"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-validateintraclasstopology"></a>

### Validar Topologia Intraclasse

<p>Esta ferramenta realiza a <b>validação topológica intraclasse automatizada</b> de uma ou mais camadas de pontos, linhas ou polígonos. Cada camada é avaliada de forma independente.</p><p><b>Verificações:</b></p>▪️ Pontos coincidentes e geometrias duplicadas;<br>▪️ Segmentos de linha sobrepostos e interseções sem vértices correspondentes;<br>▪️ Extremidades pendentes e extremidades próximas desconectadas, exceto aquelas próximas ao limite opcional da área de mapeamento;<br>▪️ Sobreposições, contenções, pequenas lacunas e vértices ausentes em limites comuns de polígonos.<p><b>Saídas:</b> camada pontual contendo todos os erros localizados e seus atributos, e relatório de qualidade em HTML.</p><p>Uma área de mapeamento opcional, contendo uma única feição poligonal, pode ser utilizada para aceitar extremidades de linhas desconectadas situadas dentro da tolerância definida para a fronteira.</p><p>Os identificadores das feições são obtidos automaticamente pela chave primária declarada pelo provedor de cada camada. Quando não existe uma chave primária declarada, utiliza-se o identificador interno da feição no QGIS. As lacunas recebem um identificador de ocorrência e apresentam os polígonos adjacentes, mas não recebem um identificador de feição próprio.</p><p>As tolerâncias lineares são expressas em <b>metros</b> e os limites de área em <b>metros quadrados</b>. São aceitos SRC geográficos e projetados; quando necessário, a ferramenta cria internamente um SRC métrico local para realizar a validação.</p><p>As tolerâncias lineares e de área devem considerar a escala de referência, a resolução do insumo, a classe da feição e a finalidade de utilização. Algumas ocorrências podem representar configurações espaciais intencionais e devem ser analisadas tecnicamente.</p><p style="color:#b00020;"><b>Importante:</b> valide e corrija as geometrias individuais antes de executar esta ferramenta. Geometrias nulas, vazias ou inválidas são ignoradas e contabilizadas no resumo da execução. As camadas de entrada não são modificadas nem corrigidas automaticamente.</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/qualy_validate_intraclass_topology.jpg" alt="Validar Topologia Intraclasse"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-raster"></a>

## Raster

<a name="pt-tool-bandarithmetic"></a>

### Aritmética de bandas

Executa uma operação aritmética entre as bandas de um raster. A fórmula predefinida é usado para calcular o Green Leaf Index (GLI) para um raster RGB. No entanto, você pode inserir sua própria fórmula.<br>Exemplos:<br>NDVI com raster RGN: ( b3 - b1) / (b3 + b1)<br>NDWI com raster RGN: ( b2 - b3) / (b2 + b3)<br>GLI com raster RGB: (2*b2 - b1 - b3) / (2*b2 + b1 + b3)<br>VARI com raster RGB: (b2 - b1) / (b2 + b1 - b3)<br>VIgreen com raster RGB: (b2 - b1) / (b2 + b1)<br>Obs.:<br>Os operadores suportados são: + , - , * , /

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_bandArithmetic.jpg" alt="Aritmética de bandas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-loadrasterbylocation"></a>

### Carregar raster pela localização

Carrega um conjunto de arquivos raster que interceptam as geometrias de uma camada vetorial de entrada.<br>Opcionalmente é possível copiar os rasters selcionados e colar em outra pasta.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_loadByLocation.jpg" alt="Carregar raster pela localização"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-histogrammatching"></a>

### Casamento de Histograma

Esta ferramenta realiza o casamento do histograma de uma camada raster em relação a outra camada raster de referência.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_histogrammatching.jpg" alt="Casamento de Histograma"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-supervisedclassification"></a>

### Classificação supervisionada

Realize a classificação supervisionada de camada raster com duas ou mais bandas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_classification.jpg" alt="Classificação supervisionada"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-bands2rgb"></a>

### Composição RGB

Realiza a combinação de três bandas em uma única imagem, apresentando-as nas bandas vermelha (R), verde (G) e Azul (B).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_rgb.jpg" alt="Composição RGB"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-compressjpeg"></a>

### Compressão JPEG

A compressão JPEG é um método "com perdas" para reduzir o tamanho de um arquivo raster (para aproximadamente 10%). O grau de compressão pode ser ajustado, permitindo um limiar entre o tamanho de armazenamento e a qualidade da imagem.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_jpeg_compress.jpg" alt="Compressão JPEG"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-definenullcell"></a>

### Definir pixel nulo

As células do raster com valores fora do intervalo (mínimo e máximo) são definidas como valor nulo.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_define_null_px.jpg" alt="Definir pixel nulo"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-splitraster"></a>

### Dividir raster

Divide um raster em pedaços menores, por blocos horizontais e verticais

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_split.jpg" alt="Dividir raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-createholesinraster"></a>

### Esburacar raster

Cria buracos em Raster definindo pixels nulos (transparentes) a partir de Camada de Polígonos.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_create_holes.jpg" alt="Esburacar raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-zonalstatistics"></a>

### Estatísticas zonais

Este algoritmo calcula estatísticas para as bandas de uma camada raster, categorizados por zonas definidas em camada vetorial do tipo polígono.<br>Os valores das células do raster onde o centro do pixel se encontra exatamente dentro do polígonos são considerados nas estatísticas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_zonalstatistics.jpg" alt="Estatísticas zonais"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-getpointvalue"></a>

### Estimar valor de ponto a partir de Raster

Esta ferramenta estima o valor dos pontos a partir de Raster, fazendo a devida interpolação dos pixels (células) mais próximos.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_getpointvalue.jpg" alt="Estimar valor de ponto a partir de Raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-extractrasterband"></a>

### Extrair banda de raster

Extrai uma das bandas de um arquivo raster (para imagens multi-bandas/multi-canal).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_extract_band.jpg" alt="Extrair banda de raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-inventoryraster"></a>

### Inventário de dados raster

Cria uma camada vetorial com o inventário de arquivos raster de uma pasta. O tipo de geometria das feições dessa camada pode ser Polígono (retângulo envolvente) ou Ponto (centroide).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_inventory.jpg" alt="Inventário de dados raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-binarythresholding"></a>

### Limiarização Binária

Cria um raster binarizado, dividindo o raster de entrada em duas classes distintas a partir de dados estatísticos (limiar inferior e superior) de amostras de áreas ou pontuais. Opcionalmente, os valores de limiar mínimo e máximo também podem ser definidos.<br>Uma classe irá corresponder aos valores compreendidos dentro do intervalo dos limiares, sendo retornado o valor 1 (verdadeiro). Já a outra classe correpondem aos valores fora do intervalo, sendo retornado o valor 0 (falso).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_thresholding.jpg" alt="Limiarização Binária"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-mosaicraster"></a>

### Mosaicar raster

Cria um mosaico: uma combinação ou mesclagem de duas ou mais imagens.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_mosaic.jpg" alt="Mosaicar raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-rescaleto8bits"></a>

### Reescalonar para 8 bits

Reescalona os valores dos pixels de raster com resolução radiométrica de 16 bits (ou até mesmo 8 bits ou float) para exatamente o intervalo de 0 a 255, criando um novo raster com 8 bits (byte) de resolução radiométrica.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_histogram.jpg" alt="Reescalonar para 8 bits"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-fillrasterwithpatches"></a>

### Remendar vazios de raster

Preenche vazios de Raster (pixels nulos) com dados obtidos de outras camadas raster menores (Remendos).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_fill_holes.jpg" alt="Remendar vazios de raster"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-rgb2hsv"></a>

### RGB para HSV

Converte os valores de vermelho, verde e azul de uma imagem RGB em imagens Matiz (H), Saturação (S) e Valor (V).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/raster_rgb2hsv.jpg" alt="RGB para HSV"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-reambulacao"></a>

## Reambulação

<a name="pt-tool-importphotos"></a>

### Fotos com geotag

Importa fotos georreferenciadas (JPEG, TIFF e DNG) para uma camada de pontos 3D. Usa coordenadas EXIF ou XMP e pode incluir orientação do drone e da câmera, campo de visão (FOV), exposição e informações de posicionamento RTK. Opcionalmente, estima o azimute pela trajetória.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/reamb_geotag.jpg" alt="Fotos com geotag"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-kmlphotos"></a>

### KML com fotos

Cria um arquivo KML incorporando nesse único arquivo todas as fotografias em formato textual base64 para ser visualizado no Google Earth.<br>As imagens são redimensionadas para um novo tamanho correspondente ao maior lado da imagem.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/reamb_kml_photos.jpg" alt="KML com fotos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-resizephotos"></a>

### Redimensionar fotos

O maior valor de largura ou altura da imagem original é redimensionado para o valor definido pelo usuário. O lado menor é redimensionado proporcionalmente.<br>Obs.: Os metadados são preservados.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/reamb_resize_photo.jpg" alt="Redimensionar fotos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-relevo"></a>

## Relevo

<a name="pt-tool-demdownloader"></a>

### Baixar MDE

Ferramenta que simplifica o download de Modelos Digitais de Elevação (MDE), permitindo ao usuário definir a área de interesse diretamente no QGIS. Suporta o acesso ao FABDEM e a outros MDEs modernos, gerando automaticamente o recorte exato da extensão selecionada para uso imediato em seus projetos. O GEM-15 oferece MDT, MDS de uma banda e MDS multibanda original, a 15 m em UTM local (altitudes EGM96).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_download.jpg" alt="Baixar MDE"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-thematicslope"></a>

### Declividade temática

Esta ferramenta calcula a declividade do terreno a partir de um MDE utilizando o GDAL. Se o MDE de entrada estiver em um SRC geográfico, ele será automaticamente reprojetado para o SRC projetado selecionado antes do cálculo da declividade. O raster de saída é gerado de acordo com a classificação temática escolhida: os estilos FAO, USDA/NRCS e Embrapa utilizam declividade em porcentagem (%), enquanto o estilo CAR / Código Florestal utiliza declividade em graus (°).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_thematicslope.jpg" alt="Declividade temática"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-setzfromdem"></a>

### Definir coordenada Z pelo MDE

Esta ferramenta substitui as coordenadas Z de uma camada existente pelo valor da célula mais próxima de um Modelo Digital de Elevação (MDE).

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_defineZ.jpg" alt="Definir coordenada Z pelo MDE"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-demdifference"></a>

### Diferença de MDE

Esta ferramenta executa a diferença entre dois Modelos Digitais de Elevação (MDE).<br>Minuendo é o raster do qual as cotas são subtraídas.<br>Subtraendo é o raster cujas cotas são subtraídas.<br>A grade de referência define a extensão, resolução e SRC da saída.<br>O outro raster é reamostrado para essa grade, e células sem valores válidos nos dois modelos tornam-se NoData.<br>Opcionalmente, multiplique o resultado por -1.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_difference.jpg" alt="Diferença de MDE"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-dem2txt"></a>

### Exportar MDE como Texto

Esta ferramenta exporta um Modelo Digital de Elevação (MDE) como um arquivo de texto (txt) para posterior transformação em nuvem de pontos.<br>Opcionalmente, as cores RGB associadas do Ortomosaico podem ser levadas para o arquivo de texto.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_dem2txt.jpg" alt="Exportar MDE como Texto"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-demfilter"></a>

### Filtro de MDE

Esta ferramenta aplica a técnica de filtragem no Raster pixel a pixel, baseando-se nos valores dos níveis de cinza dos pixels vizinhos.<br>O processo de filtragem é feito utilizando matrizes denominadas máscaras (ou kernel), as quais são aplicadas sobre a imagem.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_demfilter.jpg" alt="Filtro de MDE"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-spotelevation"></a>

### Gerar Pontos Cotados

Esta ferramenta gera uma camada de <b>pontos cotados</b> gerados a partir de um raster correspondente ao <b>Modelo Digital do Terreno</b> e uma camada vetorial do tipo linha correspondente às <b>curvas de nível</b>.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_spot_elevation.jpg" alt="Gerar Pontos Cotados"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-consistentdtm"></a>

### MDT consistente (MDT ≤ MDS)

Cria um MDT consistente na grade do MDT de entrada.<br>Em cada célula com MDT e MDS válidos, saída = min(MDT, MDS).<br>Se algum valor for NoData, a saída será NoData.<br>O MDS é reamostrado/reprojetado para a grade do MDT quando necessário.<br>Essa restrição não reconstrói a superfície real do terreno nem corrige diferenças de referencial vertical.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/relief_consistent_dtm.jpg" alt="MDT consistente (MDT ≤ MDS)"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-rv-360"></a>

## RV 360°

<a name="pt-tool-cubemap2equiretangular"></a>

### Cubemap para Equiretangular

Reconstrói uma imagem 360° no formato equiretangular a partir das seis faces de um cubemap.<br>A ferramenta lê os arquivos correspondentes às faces (+X, −X, +Y, −Y, +Z, −Z), recompõe o panorama e gera uma nova imagem no mesmo padrão da original.<br>Ideal para retornar ao formato 360° após processos de edição, anonimização ou inserção de informações nas faces do cubo.<br>Quando disponível, os metadados EXIF da imagem original podem ser reaplicados na imagem final para manter informações de GPS e compatibilidade com visualizadores 360°.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vr360_cube_eq.jpg" alt="Cubemap para Equiretangular"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-equiretangular2cubemap"></a>

### Equiretangular para Cubemap (Gerar Faces)

Converte uma imagem 360° no formato equiretangular em seis imagens correspondentes às faces de um cubo (cubemap).<br>A ferramenta cria automaticamente uma pasta ao lado do arquivo original e salva as faces com o nome do arquivo seguido do sufixo da face (+X, −X, +Y, −Y, +Z, −Z).<br>Essas imagens podem ser abertas em editores externos para tarefas como anonimização, borramento, correções nos polos ou inserção de informações.<br>A resolução das faces pode ser definida pelo usuário, permitindo escolher entre desempenho e qualidade visual.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vr360_eq_cube.jpg" alt="Equiretangular para Cubemap (Gerar Faces)"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-extractperspectiveview"></a>

### Extrair vista perspectiva

Extrai uma imagem em projeção perspectiva (pinhole) a partir de uma imagem 360° no formato equiretangular, simulando o enquadramento de uma câmera convencional orientada para uma direção específica no espaço.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vr360_extract_perspective.jpg" alt="Extrair vista perspectiva"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-group-vetor"></a>

## Vetor

<a name="pt-tool-calculatepolygonangles"></a>

### Calcular ângulos de polígono

Este algoritmo calcula os ângulos internos e externos dos vértices de uma camada de polígonos. A camada de pontos de saída tem os ângulos calculados armazenados em sua tabela de atributos.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_polygon_angles.jpg" alt="Calcular ângulos de polígono"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-connectlayers"></a>

### Conectar camadas

Gera novos vértices em polígonos para garantir a perfeita conectividade (topologia) entre duas camadas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_connectLayers.jpg" alt="Conectar camadas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-extendlines"></a>

### Estender linhas

Estende linhas nos seus pontos inicial e/ou final.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_extend_lines.jpg" alt="Estender linhas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-importcad"></a>

### Importar CAD

Importa um desenho CAD (DXF ou DWG) para um GeoPackage, detectando automaticamente o sistema de referência de coordenadas e as unidades do desenho quando possível. As entidades são organizadas em pontos, linhas, polígonos e textos e carregadas em um grupo com simbologia adaptada. Para versões DWG não suportadas pelo GDAL/OGR, a ferramenta pode utilizar opcionalmente um ODA File Converter já instalado como alternativa.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/Vect_ImportCAD.jpg" alt="Importar CAD"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-reversevertexorder"></a>

### Inverter ordem dos vértices

Inverte a ordem dos vértices para polígonos e linhas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_reverse_vertex_sequence.jpg" alt="Inverter ordem dos vértices"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-lightgeometrycleanup"></a>

### Limpeza Geométrica Leve

Esta ferramenta executa uma leve limpeza geométrica diretamente na camada de entrada.<br><br>Ela:<br>- remove da camada original as feições com geometria nula ou vazia;<br>- registra no log os IDs das feições apagadas;<br>- exporta os atributos das feições removidas para uma tabela sem geometria;<br>- remove vértices duplicados de feições lineares e poligonais.<br><br>Obs.: Geometrias inválidas não são corrigidas nem removidas por esta ferramenta.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_geometry_cleanup.jpg" alt="Limpeza Geométrica Leve"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-linestopolygon"></a>

### Linhas para polígono

Esta ferramenta gera uma camada de polígono a partir de uma camada de linhas conectadas.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_lines2polygon.jpg" alt="Linhas para polígono"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-directionalmerge"></a>

### Mesclar linhas na direção

Este algoritmo mescla linhas que compartilham uma extremidade XY e apresentam direções compatíveis, dentro de uma tolerância angular de 0 a 90 graus (inclusive). <p>Atributos:</p><ul><li>1 - mesclar apenas linhas com atributos idênticos;</li><li>2 - manter os atributos da maior parte linear original de cada cadeia mesclada.</li></ul><p>Partes nulas, vazias e degeneradas são ignoradas com aviso. Linhas fechadas são preservadas. Não há ajuste por tolerância de distância.</p>

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_directional_merge.jpg" alt="Mesclar linhas na direção"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-pointstopolygon"></a>

### Pontos para polígono

Esta ferramenta gera uma camada de polígono a partir de uma camada de pontos e seus atributos de ordem (sequência) preenchidos.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_point2polygon.jpg" alt="Pontos para polígono"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-reprojectgpkg"></a>

### Reprojetar GeoPackage

Esta ferramenta permite a conversão e reprojeção automática de todas as camadas vetoriais presentes em um arquivo GeoPackage (.GPKG) para um novo Sistema de Referência de Coordenadas (SRC) definido pelo usuário. A ferramenta facilita o trabalho com múltiplas camadas, mantendo a integridade dos dados vetoriais ao reprojetá-los em lote.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_reprojectGPKG.jpg" alt="Reprojetar GeoPackage"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-crosssections"></a>

### Seções transversais

Gera seções transversais a partir de uma camada do tipo linha.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_cross_sections.jpg" alt="Seções transversais"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-linesequence"></a>

### Sequenciar linhas

Esta ferramenta permite atribuir um valor sequencial a feições lineares conectadas, com base na ordem de conectividade entre elas. Ideal para aplicações em redes de drenagem, sistemas de irrigação, estradas, dutos e qualquer estrutura vetorial linear em que a sequência seja relevante. É possível definir o sentido da numeração (vante, ré ou ambos), aplicar agrupamentos por campo de atributo e ajustar a tolerância espacial para conexão entre os vértices. O resultado é armazenado diretamente na camada, em campos personalizados.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_line_sequence.jpg" alt="Sequenciar linhas"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-sequencepoints"></a>

### Sequenciar pontos

Este script preenche um determinado atributo das feições de uma camada de pontos de acordo com sua sequência em relação ao polígono de outra camada.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_sequence_points.jpg" alt="Sequenciar pontos"></td>
    </tr>
  </tbody>
</table>
</div>

<a name="pt-tool-overlapping"></a>

### Sobreposição de polígonos

Identifica a sobreposição entre feições de uma camada do tipo polígono.<br>O campo identificador único opcional é utilizado para preencher ID1 e ID2 na saída. Se nenhum campo for selecionado, é utilizado o ID interno da feição no QGIS.

<div align="center">
<table style="text-align: left; width: 275px;" border="0" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td><img src="https://github.com/LEOXINGU/lftools/blob/main/images/tutorial/vect_overlapping.jpg" alt="Sobreposição de polígonos"></td>
    </tr>
  </tbody>
</table>
</div>
