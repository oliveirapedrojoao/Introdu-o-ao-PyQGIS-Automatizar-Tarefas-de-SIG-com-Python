for camada in (museus, concelhos):
    print(camada.name(), camada.featureCount(), camada.crs().authid())

for campo in museus.fields():
    print(campo.name(), campo.typeName())
