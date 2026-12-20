resultado = processing.run(
    "native:dissolve",
    {
        "INPUT": concelhos,
        "FIELD": ["distrito"],
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)
distritos = resultado["OUTPUT"]
distritos.setName("distritos")
QgsProject.instance().addMapLayer(distritos)
print(distritos.featureCount())
