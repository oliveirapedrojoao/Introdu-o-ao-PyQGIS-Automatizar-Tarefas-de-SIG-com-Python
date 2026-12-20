cores = {
    "geral": "#9e9e9e",
    "arte": "#e7298a",
    "religião": "#7570b3",
    "casa-museu": "#d95f02",
    "ciência e técnica": "#1b9e77",
    "arqueologia e história": "#a6761d",
    "etnografia": "#66a61e",
    "centro de interpretação": "#e6ab02",
}

categorias = []
for valor, cor in cores.items():
    simbolo = QgsMarkerSymbol.createSimple({
        "name": "circle",
        "color": cor,
        "size": "2",
        "outline_color": "white",
        "outline_width": "0.2",
    })
    categorias.append(QgsRendererCategory(valor, simbolo, valor))

renderizador = QgsCategorizedSymbolRenderer("tipo", categorias)
continente.setRenderer(renderizador)
continente.triggerRepaint()
