"""Mapa dos museus de Portugal continental por distrito.

Script da lição "Introdução ao PyQGIS". Abra-o no editor de Python
do QGIS e execute-o. Altere a variável pasta se guardou os dados
noutro lugar.
"""
from pathlib import Path

from qgis import processing
from qgis.core import (
    Qgis,
    QgsCategorizedSymbolRenderer,
    QgsCoordinateReferenceSystem,
    QgsFeatureRequest,
    QgsFillSymbol,
    QgsGraduatedSymbolRenderer,
    QgsLayoutExporter,
    QgsLayoutItemLabel,
    QgsLayoutItemLegend,
    QgsLayoutItemMap,
    QgsLayoutItemPage,
    QgsLayoutItemScaleBar,
    QgsLayoutPoint,
    QgsLayoutSize,
    QgsMarkerSymbol,
    QgsPrintLayout,
    QgsProject,
    QgsRendererCategory,
    QgsRendererRange,
    QgsTextFormat,
    QgsVectorLayer,
    edit,
)

# 1. Dados de entrada
pasta = Path.home() / "pyqgis-museus"
projeto = QgsProject.instance()

uri = (
    f"{(pasta / 'museus.csv').as_uri()}?type=csv&delimiter=,"
    "&xField=longitude&yField=latitude&crs=EPSG:4326"
    "&detectTypes=yes&encoding=UTF-8"
)
museus = QgsVectorLayer(uri, "museus (CSV)", "delimitedtext")
concelhos = QgsVectorLayer(
    f"{pasta / 'concelhos.gpkg'}|layername=concelhos", "concelhos", "ogr"
)
if not (museus.isValid() and concelhos.isValid()):
    raise RuntimeError(f"Não foi possível abrir os dados em {pasta}")

# 2. Cópia editável no sistema PT-TM06 (EPSG:3763)
resultado = processing.run(
    "native:reprojectlayer",
    {
        "INPUT": museus,
        "TARGET_CRS": QgsCoordinateReferenceSystem("EPSG:3763"),
        "OUTPUT": str(pasta / "museus_tm06.gpkg"),
    },
)
museus_tm06 = QgsVectorLayer(resultado["OUTPUT"], "museus_tm06", "ogr")

# 3. Correção documentada: ano de abertura do Museu Nacional dos Coches
pedido = QgsFeatureRequest().setFilterExpression(
    "\"nome\" = 'Museu Nacional dos Coches'"
)
with edit(museus_tm06):
    for elemento in museus_tm06.getFeatures(pedido):
        elemento["ano"] = 1905
        museus_tm06.updateFeature(elemento)

# 4. Concelho e distrito de cada museu, por localização
museus_local = processing.run(
    "native:joinattributesbylocation",
    {
        "INPUT": museus_tm06,
        "JOIN": concelhos,
        "PREDICATE": [5],
        "JOIN_FIELDS": ["concelho", "distrito"],
        "METHOD": 1,
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)["OUTPUT"]

# 5. Só os museus de Portugal continental
continente = processing.run(
    "native:extractbyexpression",
    {
        "INPUT": museus_local,
        "EXPRESSION": "\"distrito\" IS NOT NULL",
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)["OUTPUT"]
continente.setName("museus do continente")

# 6. Distritos, contagem e densidade por 1.000 km2
distritos = processing.run(
    "native:dissolve",
    {"INPUT": concelhos, "FIELD": ["distrito"], "OUTPUT": "TEMPORARY_OUTPUT"},
)["OUTPUT"]
contados = processing.run(
    "native:countpointsinpolygon",
    {
        "POLYGONS": distritos,
        "POINTS": continente,
        "FIELD": "n_museus",
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)["OUTPUT"]
resultado = processing.run(
    "native:fieldcalculator",
    {
        "INPUT": contados,
        "FIELD_NAME": "por_1000_km2",
        "FIELD_TYPE": 0,
        "FIELD_PRECISION": 1,
        "FORMULA": "\"n_museus\" / (area($geometry) / 1000000000)",
        "OUTPUT": str(pasta / "distritos_museus.gpkg"),
    },
)
por_distrito = QgsVectorLayer(
    resultado["OUTPUT"], "museus por 1.000 km²", "ogr"
)

# 7. Simbologia
cores = {
    "geral": "#ffffff",
    "arte": "#cc79a7",
    "religião": "#0072b2",
    "casa-museu": "#d55e00",
    "ciência e técnica": "#009e73",
    "arqueologia e história": "#e69f00",
    "etnografia": "#56b4e9",
    "centro de interpretação": "#f0e442",
}
categorias = []
for valor, cor in cores.items():
    simbolo = QgsMarkerSymbol.createSimple({
        "name": "circle", "color": cor, "size": "2",
        "outline_color": "#333333", "outline_width": "0.2",
    })
    categorias.append(QgsRendererCategory(valor, simbolo, valor))
continente.setRenderer(QgsCategorizedSymbolRenderer("tipo", categorias))

classes = [
    (0, 2.5, "até 2,5", "#f2f2f2"),
    (2.5, 5, "2,6 a 5,0", "#d4d4d4"),
    (5, 10, "5,1 a 10,0", "#ababab"),
    (10, 25, "10,1 a 25,0", "#808080"),
    (25, 100, "mais de 25,0", "#525252"),
]
intervalos = []
for minimo, maximo, rotulo, cor in classes:
    simbolo = QgsFillSymbol.createSimple({
        "color": cor, "outline_color": "#666666", "outline_width": "0.2",
    })
    intervalos.append(QgsRendererRange(minimo, maximo, simbolo, rotulo))
por_distrito.setRenderer(
    QgsGraduatedSymbolRenderer("por_1000_km2", intervalos)
)

projeto.addMapLayers([por_distrito, continente])

# 8. Composição e exportação
gestor = projeto.layoutManager()
nome = "Museus por distrito"
antiga = gestor.layoutByName(nome)
if antiga:
    gestor.removeLayout(antiga)

composicao = QgsPrintLayout(projeto)
composicao.initializeDefaults()
composicao.setName(nome)
gestor.addLayout(composicao)
pagina = composicao.pageCollection().page(0)
pagina.setPageSize("A4", QgsLayoutItemPage.Orientation.Portrait)

mapa = QgsLayoutItemMap(composicao)
composicao.addLayoutItem(mapa)
mapa.attemptMove(QgsLayoutPoint(10, 25))
mapa.attemptResize(QgsLayoutSize(125, 240))
mapa.setCrs(QgsCoordinateReferenceSystem("EPSG:3763"))
mapa.setLayers([continente, por_distrito])
extensao = por_distrito.extent()
extensao.grow(15000)
mapa.zoomToExtent(extensao)

escala = QgsLayoutItemScaleBar(composicao)
escala.setStyle("Single Box")
escala.setUnits(Qgis.DistanceUnit.Kilometers)
escala.setNumberOfSegments(2)
escala.setNumberOfSegmentsLeft(0)
escala.setUnitsPerSegment(50)
escala.setUnitLabel("km")
escala.setLinkedMap(mapa)
escala.update()
composicao.addLayoutItem(escala)
escala.attemptMove(QgsLayoutPoint(140, 245))

titulo = QgsLayoutItemLabel(composicao)
titulo.setText("Museus no Wikidata em Portugal continental")
formato = QgsTextFormat()
formato.setSize(18)
titulo.setTextFormat(formato)
composicao.addLayoutItem(titulo)
titulo.attemptMove(QgsLayoutPoint(10, 10))
titulo.attemptResize(QgsLayoutSize(190, 12))

legenda = QgsLayoutItemLegend(composicao)
legenda.setLinkedMap(mapa)
legenda.setAutoUpdateModel(False)
raiz = legenda.model().rootGroup()
raiz.clear()
raiz.addLayer(continente)
raiz.addLayer(por_distrito)
composicao.addLayoutItem(legenda)
legenda.attemptMove(QgsLayoutPoint(140, 110))

nota = QgsLayoutItemLabel(composicao)
nota.setText("Dados: Wikidata (CC0) e CAOP 2025 (DGT).")
composicao.addLayoutItem(nota)
nota.attemptMove(QgsLayoutPoint(10, 270))
nota.attemptResize(QgsLayoutSize(190, 8))

exportador = QgsLayoutExporter(composicao)
definicoes = QgsLayoutExporter.ImageExportSettings()
definicoes.dpi = 150
definicoes.generateWorldFile = False
definicoes.exportMetadata = False
exportador.exportToImage(str(pasta / "mapa_museus.png"), definicoes)
exportador.exportToPdf(
    str(pasta / "mapa_museus.pdf"), QgsLayoutExporter.PdfExportSettings()
)

# 9. Resumo
print("Museus no CSV:", museus.featureCount())
print("Museus no continente:", continente.featureCount())
print("Mapa exportado para", pasta / "mapa_museus.pdf")
