"""Prepara museus.csv a partir do extrato do Wikidata (consulta_wikidata.rq).

Regras (descritas no Apêndice 1 da lição):
1. Um registo por museu; com várias coordenadas, fica a primeira por ordem
   alfabética, e com vários lugares, o primeiro por ordem alfabética.
2. O ano é o mais antigo entre a data de fundação (P571) e a data de
   abertura oficial (P1619); anos fora do intervalo 1500-2026 ficam vazios.
3. O tipo resulta dos tipos do Wikidata (P31) e, quando estes são genéricos,
   de palavras do nome, pela ordem da lista TIPOS.
"""
import csv
import re
import sys
from collections import defaultdict

ENTRADA, SAIDA = sys.argv[1], sys.argv[2]

# (tipo, tipos do Wikidata, expressão regular aplicada ao nome)
TIPOS = [
    ("casa-museu", {"casa-museu", "historic house museum", "museu-casa",
                    "museu biográfico", "artist museum"},
     r"\bcasa[- ]museu\b"),
    ("religião", {"museu religioso", "museu de arte sacra", "museu judaico",
                  "igreja", "capela", "convento", "mosteiro", "catedral",
                  "sinagoga", "basílica", "igreja paroquial", "santuário"},
     r"\bigreja\b|\bcapela\b|\bconvento\b|\bmosteiro\b|\bsé\b|"
     r"\bbasílica\b|\bsinagoga\b|\bsacra\b|\bmisericórdia\b|\bsantuário\b|"
     r"\breligios|\bjudaic|\bmariano\b"),
    ("arte", {"museu de arte", "galeria de arte", "parque de escultura",
              "museu de arte contemporânea", "museu de fotografia",
              "museu de arte moderna", "museu de artes decorativas"},
     r"\barte\b|\bartes\b|\bpintura\b|\bescultura\b|\bfotografia\b"),
    ("arqueologia e história",
     {"museu de arqueologia", "museu de história", "museu militar",
      "city museum", "museu da cidade", "museu histórico"},
     r"arqueol|\bhistória\b|\bmilitar\b|\bcidade\b|\bromano\b"),
    ("etnografia", {"museu etnográfico", "ecomuseu", "museu de etnografia",
                    "museu ao ar livre"},
     r"etnogr|\brural\b|ecomuseu|\balfaia|\bmoinho|\blagar\b|\bazeite\b|\bvinho\b|\bpão\b"),
    ("ciência e técnica",
     {"museu de ciência", "museu de história natural", "centro científico",
      "museu dos caminhos de ferro", "museu da indústria", "navio-museu",
      "museu de tecnologia", "museu de ciência e tecnologia",
      "museu de transportes", "museu marítimo"},
     r"ciência|ferrovi|industri|\bmarinha\b|\bmar\b|\bcarris\b|geológ|"
     r"\bmineiro|\bminas\b|eletricidade|\bnatural\b"),
    ("centro de interpretação", {"centro de interpretação"},
     r"centro de interpretação|\bnúcleo\b"),
]


def ano(valor):
    m = re.match(r"(-?\d{4})", valor or "")
    if m and 1500 <= int(m.group(1)) <= 2026:
        return int(m.group(1))
    return None


def tipo_de(tipos_wd, nome):
    tipos_wd = {t.lower() for t in tipos_wd}
    for tipo, conjunto, _ in TIPOS:
        if tipos_wd & conjunto:
            return tipo
    for tipo, _, padrao in TIPOS:
        if re.search(padrao, nome, re.I):
            return tipo
    return "geral"


registos = defaultdict(lambda: {"tipos": set(), "anos": set(),
                                "lugares": set(), "coords": set()})
with open(ENTRADA, encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        r = registos[linha["museu"].rsplit("/", 1)[1]]
        r["nome"] = linha["museuLabel"]
        r["tipos"].add(linha["tipoLabel"])
        for campo in ("inicio", "abertura"):
            a = ano(linha[campo])
            if a:
                r["anos"].add(a)
        if linha["lugarLabel"] and not re.fullmatch(r"Q\d+", linha["lugarLabel"]):
            r["lugares"].add(linha["lugarLabel"])
        r["coords"].add(linha["coord"])

saida = []
for qid, r in registos.items():
    lon, lat = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", sorted(r["coords"])[0]).groups()
    saida.append({
        "wikidata_id": qid,
        "nome": r["nome"],
        "tipo": tipo_de(r["tipos"], r["nome"]),
        "ano": min(r["anos"]) if r["anos"] else "",
        "lugar": sorted(r["lugares"])[0] if r["lugares"] else "",
        "longitude": round(float(lon), 5),
        "latitude": round(float(lat), 5),
    })
saida.sort(key=lambda x: x["nome"].casefold())

with open(SAIDA, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(saida[0]))
    w.writeheader()
    w.writerows(saida)
print(len(saida), "museus")
