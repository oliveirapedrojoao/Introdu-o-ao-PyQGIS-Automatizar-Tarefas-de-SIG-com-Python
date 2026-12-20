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
        "name": "circle",
        "color": cor,
        "size": "2",
        "outline_color": "#333333",
        "outline_width": "0.2",
    })
    categorias.append(QgsRendererCategory(valor, simbolo, valor))

renderizador = QgsCategorizedSymbolRenderer("tipo", categorias)
continente.setRenderer(renderizador)
continente.triggerRepaint()
