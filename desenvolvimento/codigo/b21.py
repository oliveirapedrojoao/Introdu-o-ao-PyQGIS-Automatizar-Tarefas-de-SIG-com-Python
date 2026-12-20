classes = [
    (0, 2.5, "menos de 2,5", "#fee5d9"),
    (2.5, 5, "2,5 a 5", "#fcae91"),
    (5, 10, "5 a 10", "#fb6a4a"),
    (10, 25, "10 a 25", "#de2d26"),
    (25, 100, "mais de 25", "#a50f15"),
]

intervalos = []
for minimo, maximo, rotulo, cor in classes:
    simbolo = QgsFillSymbol.createSimple({
        "color": cor,
        "outline_color": "#7f7f7f",
        "outline_width": "0.2",
    })
    intervalos.append(QgsRendererRange(minimo, maximo, simbolo, rotulo))

renderizador = QgsGraduatedSymbolRenderer("por_1000_km2", intervalos)
por_distrito.setRenderer(renderizador)
por_distrito.triggerRepaint()
