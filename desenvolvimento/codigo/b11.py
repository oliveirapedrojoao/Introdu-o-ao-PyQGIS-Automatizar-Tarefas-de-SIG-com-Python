resultado = processing.run(
    "native:reprojectlayer",
    {
        "INPUT": museus,
        "TARGET_CRS": QgsCoordinateReferenceSystem("EPSG:3763"),
        "OUTPUT": str(pasta / "museus_tm06.gpkg"),
    },
)
print(resultado)

museus_tm06 = QgsVectorLayer(resultado["OUTPUT"], "museus_tm06", "ogr")
QgsProject.instance().addMapLayer(museus_tm06)
print(museus_tm06.crs().authid())
