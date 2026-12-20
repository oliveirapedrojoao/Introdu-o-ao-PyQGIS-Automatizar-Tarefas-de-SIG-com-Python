"""Gera uma cópia da lição que o GitHub mostra com as figuras.

O ficheiro a submeter ao Programming Historian é licao/introducao-pyqgis.md.
As etiquetas {% include figure.html %} só funcionam no site do PH (Jekyll),
por isso esta cópia troca-as por imagens Markdown normais.
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LICAO = "introducao-pyqgis"
ORIGEM = REPO / "licao" / f"{LICAO}.md"
DESTINO = REPO / "pre-visualizacao" / f"{LICAO}.md"


def figura(m):
    atributos = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
    return (f'![{atributos["alt"]}](../images/{LICAO}/{atributos["filename"]})\n\n'
            f'*{atributos["caption"]}*')


texto = ORIGEM.read_text(encoding="utf-8")
_, cabecalho, corpo = texto.split("---", 2)
titulo = re.search(r'title: "(.*)"', cabecalho).group(1)
autor = re.search(r"authors:\n- (.*)", cabecalho).group(1)

corpo = corpo.replace("{% include toc.html %}\n", "")
corpo = re.sub(r"\{% include figure\.html (.*?) %\}", figura, corpo)
corpo = corpo.replace("](/pt/", "](https://programminghistorian.org/pt/")
corpo = corpo.replace("](/assets/", "](../assets/")

aviso = (f"# {titulo}\n\n{autor}\n\n"
         "> Versão para leitura no GitHub. O ficheiro a submeter ao "
         "*Programming Historian* é [`licao/introducao-pyqgis.md`]"
         "(../licao/introducao-pyqgis.md).\n")
DESTINO.write_text(aviso + corpo, encoding="utf-8")
print(DESTINO.relative_to(REPO))
