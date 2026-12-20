arvore = QgsProject.instance().layerTreeRoot()
visiveis = (continente.id(), por_distrito.id())
for no in arvore.findLayers():
    no.setItemVisibilityChecked(no.layerId() in visiveis)

iface.setActiveLayer(por_distrito)
iface.zoomToActiveLayer()
