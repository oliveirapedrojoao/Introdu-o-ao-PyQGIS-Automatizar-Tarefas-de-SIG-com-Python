caminho_gpkg = pasta / "concelhos.gpkg"
concelhos = QgsVectorLayer(
    f"{caminho_gpkg}|layername=concelhos", "concelhos", "ogr"
)
print(concelhos.isValid())
QgsProject.instance().addMapLayer(concelhos, False)
QgsProject.instance().layerTreeRoot().addLayer(concelhos)
