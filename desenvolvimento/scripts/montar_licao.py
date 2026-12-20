"""Monta introducao-pyqgis.md a partir do modelo, dos blocos de código e das figuras."""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent      # desenvolvimento/
REPO = RAIZ.parent
LICAO = "introducao-pyqgis"

FIGURAS = {
 1: ("Imagem da janela do QGIS com um projeto vazio. Na parte inferior, o painel Linha de Comandos Python está dividido em duas zonas, contornadas a azul. À esquerda, com o número 1, a consola mostra dois comandos e o resultado EPSG:4326. À direita, com o número 2, o editor mostra um script de cinco linhas gravado no ficheiro primeiros_comandos.py.",
     "A consola de Python (1) e o editor (2) abertos na parte inferior da janela do QGIS."),
 2: ("Imagem da janela do QGIS depois de carregar o ficheiro CSV. No painel Camadas, a camada museus (CSV) está assinalada com o número 1. No mapa, assinalado com o número 2, os pontos vermelhos dos museus desenham a forma de Portugal continental, à direita, e os arquipélagos dos Açores e da Madeira, à esquerda e em baixo. Na consola, o resultado True está assinalado com o número 3.",
     "A camada de pontos no painel Camadas (1) e no mapa (2). A consola confirma que a camada é válida (3)."),
 3: ("Imagem da janela do QGIS com duas camadas. No painel Camadas, a camada concelhos, por baixo de museus (CSV), está assinalada com o número 1. No mapa, assinalado com o número 2, os polígonos cinzentos dos concelhos de Portugal continental aparecem por baixo dos pontos vermelhos.",
     "A camada dos concelhos fica no fim da lista de camadas (1) e, por isso, é desenhada por baixo dos pontos (2)."),
 4: ("Imagem da janela do QGIS com a camada de pontos filtrada. No painel Camadas, a camada museus (CSV), com o ícone de filtro, está assinalada com o número 1. No mapa, assinalado com o número 2, só aparecem os museus sem ano. Na consola, o valor 292 está assinalado com o número 3 e os nomes dos três primeiros museus sem ano com o número 4.",
     "A camada filtrada (1) mostra no mapa só os museus sem ano (2). A consola indica 292 elementos (3) e os três primeiros (4)."),
 5: ("Imagem da janela do QGIS com o painel Ferramentas de processamento aberto à esquerda. A pesquisa reproj mostra o algoritmo Reprojetar camada, assinalado com o número 1. Na consola, a ajuda do algoritmo começa pela linha Reprojetar camada (native:reprojectlayer), assinalada com o número 2, e a lista de parâmetros começa por INPUT, assinalado com o número 3.",
     "O algoritmo na caixa de ferramentas, com o nome traduzido (1), e a ajuda na consola, com o identificador (2) e os parâmetros (3)."),
 6: ("Imagem da janela do QGIS 3.34. Na consola, a linha 489 Museu Nacional dos Coches NULL está assinalada com o número 1, e o novo valor, 1905, com o número 2. Por cima do mapa, a tabela de atributos da camada museus_tm06, filtrada pelo nome do museu, mostra o valor 1905 no campo ano, assinalado com o número 3.",
     "O ano em falta (1), o valor corrigido na consola (2) e o mesmo valor na tabela de atributos (3)."),
 7: ("Imagem da janela do QGIS. No painel Camadas, a nova camada distritos, no topo da lista, está assinalada com o número 1. No mapa, assinalado com o número 2, Portugal continental aparece dividido em 18 polígonos, um por distrito. Na consola, o valor 18 está assinalado com o número 3.",
     "A camada dos distritos (1), desenhada por cima das outras (2), e o número de polígonos (3)."),
 8: ("Imagem da janela do QGIS. No painel Camadas, só as camadas museus do continente e museus por 1.000 km² estão visíveis. A legenda da primeira, com uma cor diferente para cada um dos oito tipos de museu, está assinalada com o número 1. No mapa, assinalado com o número 2, Portugal continental aparece com os pontos coloridos por tipo, sobre os distritos ainda sem simbologia própria.",
     "A simbologia categorizada no painel Camadas (1) e no mapa (2)."),
 9: ("Imagem da janela do QGIS. No painel Camadas, a legenda da camada museus por 1.000 km², com cinco classes em tons de cinzento, de até 2,5 a mais de 25,0, está assinalada com o número 1. No mapa, assinalado com o número 2, os distritos aparecem em tons de cinzento, mais escuros em Lisboa e no Porto e mais claros no interior, com os pontos coloridos dos museus por cima.",
     "As cinco classes da simbologia graduada no painel Camadas (1) e o mapa coroplético resultante (2)."),
 10: ("Imagem do editor de composições do QGIS. No centro, uma página A4 em branco, na vertical, está assinalada com o número 1.",
      "A composição Museus por distrito, com uma página A4 na vertical e ainda sem elementos (1)."),
 11: ("Imagem do editor de composições do QGIS. Na parte esquerda da página, o mapa de Portugal continental, com os distritos em tons de cinzento e os pontos dos museus, está assinalado com o número 1. À direita, em baixo, a escala com dois segmentos de 50 km está assinalada com o número 2.",
      "O mapa (1) e a escala (2) acrescentados à composição."),
 12: ("Imagem do editor de composições do QGIS com a composição completa. No topo, o título Museus no Wikidata em Portugal continental está assinalado com o número 1. À direita do mapa, a legenda com os tipos de museu e as classes de densidade está assinalada com o número 2. Em baixo, a nota sobre a origem dos dados está assinalada com o número 3.",
      "A composição com o título (1), a legenda (2) e a nota sobre a origem dos dados (3)."),
 13: ("Mapa de Portugal continental com o título Museus no Wikidata em Portugal continental. Os 18 distritos estão em cinco tons de cinzento, conforme o número de museus por 1.000 km². Lisboa tem o tom mais escuro e o Porto o seguinte. Braga, Viana do Castelo, Aveiro, Leiria, Coimbra, Setúbal e Faro ficam na classe de 5,1 a 10,0, e Bragança, Vila Real e Évora têm o tom mais claro. Os museus aparecem como pequenos pontos coloridos por tipo, com contorno escuro. A legenda e uma escala de 100 km estão à direita do mapa e, em baixo, uma nota indica que os dados vêm do Wikidata e da CAOP 2025.",
      "O mapa exportado para PNG."),
}


def bloco(caminho):
    codigo = Path(caminho).read_text(encoding="utf-8").rstrip("\n")
    return f"```python\n{codigo}\n```"


def figura(n):
    alt, legenda = FIGURAS[n]
    assert '"' not in alt + legenda, n
    return (f'{{% include figure.html filename="{LICAO}-{n:02d}.png" '
            f'alt="{alt}" caption="Figura {n}: {legenda}" %}}')


def montar(modelo, destino):
    texto = Path(modelo).read_text(encoding="utf-8")
    texto = re.sub(r"\{\{(b\d\d)\}\}",
                   lambda m: bloco(RAIZ / "codigo" / f"{m.group(1)}.py"), texto)
    texto = texto.replace("{{apendice}}", bloco(RAIZ / "codigo" / "apendice.py"))
    texto = texto.replace("{{executar}}",
                          bloco(REPO / "assets" / LICAO / "executar_fora_do_qgis.py"))
    texto = re.sub(r"\{\{FIG:(\d\d)\}\}", lambda m: figura(int(m.group(1))), texto)
    assert "{{" not in texto, re.findall(r"\{\{[^}]*\}\}", texto)
    Path(destino).write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    montar(RAIZ / "licao_modelo.md", REPO / "licao" / f"{LICAO}.md")
    print("ok")
