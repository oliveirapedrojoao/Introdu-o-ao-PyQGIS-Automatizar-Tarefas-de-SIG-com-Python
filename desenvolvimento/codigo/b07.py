from collections import Counter

por_tipo = Counter(e["tipo"] for e in museus.getFeatures())
for tipo, n in por_tipo.most_common():
    print(tipo, n)
