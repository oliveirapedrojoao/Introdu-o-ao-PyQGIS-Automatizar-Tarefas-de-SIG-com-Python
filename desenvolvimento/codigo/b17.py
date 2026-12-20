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
QgsProject.instance().addMapLayer(por_distrito, False)
QgsProject.instance().layerTreeRoot().addLayer(por_distrito)
