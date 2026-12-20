from itertools import islice

for elemento in islice(museus.getFeatures(), 3):
    ponto = elemento.geometry().asPoint()
    print(elemento["nome"], "|", elemento["tipo"], "|", elemento["ano"])
    print("   ", ponto.x(), ponto.y(), elemento["lugar"][:50])
