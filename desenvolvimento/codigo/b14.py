resultado = processing.run(
    "native:extractbyexpression",
    {
        "INPUT": museus_local,
        "EXPRESSION": "\"distrito\" IS NOT NULL",
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)
continente = resultado["OUTPUT"]
continente.setName("museus do continente")
QgsProject.instance().addMapLayer(continente)
print(museus_local.featureCount(), continente.featureCount())
