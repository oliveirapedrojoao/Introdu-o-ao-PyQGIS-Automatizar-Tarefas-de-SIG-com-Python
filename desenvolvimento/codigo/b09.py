museus.setSubsetString("\"ano\" IS NULL")
print(museus.featureCount())

for elemento in islice(museus.getFeatures(), 3):
    print(elemento["nome"], elemento["ano"])

museus.setSubsetString("")
print(museus.featureCount())
