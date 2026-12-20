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
        "color": cor,
        "outline_color": "#666666",
        "outline_width": "0.2",
    })
    intervalos.append(QgsRendererRange(minimo, maximo, simbolo, rotulo))

renderizador = QgsGraduatedSymbolRenderer("por_1000_km2", intervalos)
por_distrito.setRenderer(renderizador)
por_distrito.triggerRepaint()
