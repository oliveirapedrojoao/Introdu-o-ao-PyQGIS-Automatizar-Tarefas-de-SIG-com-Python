resultado = processing.run(
    "native:joinattributesbylocation",
    {
        "INPUT": museus_tm06,
        "JOIN": concelhos,
        "PREDICATE": [5],
        "JOIN_FIELDS": ["concelho", "distrito"],
        "METHOD": 1,
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)
museus_local = resultado["OUTPUT"]
museus_local.setName("museus")
QgsProject.instance().addMapLayer(museus_local)

nomes = [e["distrito"] or "(sem distrito)" for e in museus_local.getFeatures()]
quantos = Counter(nomes)
print(quantos.most_common(4))
print(quantos["(sem distrito)"])
