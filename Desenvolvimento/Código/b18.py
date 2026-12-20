pedido = QgsFeatureRequest()
pedido.addOrderBy("por_1000_km2", False)

total = 0
for distrito in por_distrito.getFeatures(pedido):
    n = int(distrito["n_museus"])
    print(distrito["distrito"], n, round(distrito["por_1000_km2"], 1))
    total += n

print("Total contado:", total, "de", continente.featureCount())
