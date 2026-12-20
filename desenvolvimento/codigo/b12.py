pedido = QgsFeatureRequest().setFilterExpression(
    "\"nome\" = 'Museu Nacional dos Coches'"
)
elemento = next(museus_tm06.getFeatures(pedido))
print(elemento.id(), elemento["nome"], elemento["ano"])

with edit(museus_tm06):
    elemento["ano"] = 1905
    museus_tm06.updateFeature(elemento)

print(next(museus_tm06.getFeatures(pedido))["ano"])
