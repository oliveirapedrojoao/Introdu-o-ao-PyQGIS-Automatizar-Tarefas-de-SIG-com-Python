expressao = "\"nome\" LIKE 'Museu Nacional%'"
pedido = QgsFeatureRequest().setFilterExpression(expressao)

for elemento in museus.getFeatures(pedido):
    print(elemento["nome"])
