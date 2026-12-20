exportador = QgsLayoutExporter(composicao)

definicoes = QgsLayoutExporter.ImageExportSettings()
definicoes.dpi = 150
definicoes.generateWorldFile = False
definicoes.exportMetadata = False
estado = exportador.exportToImage(
    str(pasta / "mapa_museus.png"), definicoes
)
print(estado == QgsLayoutExporter.ExportResult.Success)

estado = exportador.exportToPdf(
    str(pasta / "mapa_museus.pdf"),
    QgsLayoutExporter.PdfExportSettings(),
)
print(estado == QgsLayoutExporter.ExportResult.Success)
