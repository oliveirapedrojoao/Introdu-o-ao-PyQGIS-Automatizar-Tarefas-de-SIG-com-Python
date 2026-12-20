caminho_csv = pasta / "museus.csv"
uri = (
    f"{caminho_csv.as_uri()}?type=csv&delimiter=,"
    "&xField=longitude&yField=latitude&crs=EPSG:4326"
    "&detectTypes=yes&encoding=UTF-8"
)
museus = QgsVectorLayer(uri, "museus (CSV)", "delimitedtext")
print(museus.isValid())
QgsProject.instance().addMapLayer(museus)
