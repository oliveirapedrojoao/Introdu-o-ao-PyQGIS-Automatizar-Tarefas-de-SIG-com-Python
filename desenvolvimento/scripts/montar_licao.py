"""Monta introducao-pyqgis.md a partir do modelo, dos blocos de código e das figuras."""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent      # desenvolvimento/
REPO = RAIZ.parent
LICAO = "introducao-pyqgis"

FIGURAS = {
 1: ("Captura de ecrã da janela do QGIS com um projeto vazio. Na parte inferior, o painel da consola de Python está dividido em duas zonas, contornadas a azul. À esquerda, com o número 1, a consola mostra dois comandos e o resultado EPSG:4326. À direita, com o número 2, o editor mostra um script de cinco linhas guardado no ficheiro primeiros_comandos.py.",
     "A consola de Python (1) e o editor (2) abertos na parte inferior da janela do QGIS."),
 2: ("Captura de ecrã do QGIS com um projeto vazio. Na consola de Python, os três comandos devolvem o número da versão do QGIS e o código EPSG:4326, assinalados com o número 1. Na barra de estado, no canto inferior direito, o mesmo código EPSG:4326 está assinalado com o número 2.",
     "A consola mostra a versão do QGIS e o sistema de coordenadas do projeto (1). O mesmo código aparece na barra de estado (2)."),
 3: ("Captura de ecrã do QGIS. Na consola de Python, o código do módulo pathlib devolve o caminho /home/utilizador/pyqgis-museus e o valor True, assinalados com o número 1.",
     "O caminho da pasta de dados e a confirmação de que a pasta existe (1)."),
 4: ("Captura de ecrã do QGIS depois de carregar o ficheiro CSV. No painel Camadas, a camada museus (CSV) está assinalada com o número 1. No mapa, assinalado com o número 2, os pontos vermelhos dos museus desenham a forma de Portugal continental, à direita, e os arquipélagos dos Açores e da Madeira, à esquerda e em baixo. Na consola, o resultado True está assinalado com o número 3.",
     "A camada de pontos no painel Camadas (1) e no mapa (2). A consola confirma que a camada é válida (3)."),
 5: ("Captura de ecrã do QGIS com duas camadas. No painel Camadas, a camada concelhos, por baixo de museus (CSV), está assinalada com o número 1. No mapa, assinalado com o número 2, os polígonos cinzentos dos concelhos de Portugal continental aparecem por baixo dos pontos vermelhos.",
     "A camada dos concelhos fica no fim da lista de camadas (1) e, por isso, é desenhada por baixo dos pontos (2)."),
 6: ("Captura de ecrã do QGIS. Na consola, as linhas museus (CSV) 554 EPSG:4326 e concelhos 278 EPSG:3763 estão assinaladas com o número 1, e a lista dos sete campos da camada de pontos, de wikidata_id a latitude, com o número 2. Na barra de estado, o código EPSG:4326 está assinalado com o número 3.",
     "O número de elementos e o sistema de coordenadas de cada camada (1), os campos da camada de pontos (2) e o sistema do projeto na barra de estado (3)."),
 7: ("Captura de ecrã do QGIS. Na consola, seis linhas assinaladas com o número 1 mostram o nome, o tipo, o ano, as coordenadas e o lugar dos três primeiros museus: Adega em Alcobaça, Agromuseu Municipal Dona Julinha e Alfândega Nova (Porto), todos com o ano NULL.",
     "Os atributos e as coordenadas dos três primeiros museus da camada (1)."),
 8: ("Captura de ecrã do QGIS. Na consola, oito linhas assinaladas com o número 1 mostram o número de museus de cada tipo, de geral 258 a centro de interpretação 28.",
     "O número de museus de cada tipo, do mais frequente para o menos frequente (1)."),
 9: ("Captura de ecrã do QGIS com a consola mais alta do que nas figuras anteriores. Na consola, assinalada com o número 1, uma lista de 17 nomes começados por Museu Nacional, do Museu Nacional da Imprensa, Jornais e Artes Gráficas ao Museu Nacional Grão Vasco.",
     "Os 17 museus cujo nome começa por Museu Nacional (1)."),
 10: ("Captura de ecrã do QGIS com a camada de pontos filtrada. No painel Camadas, a camada museus (CSV), com o ícone de filtro, está assinalada com o número 1. No mapa, assinalado com o número 2, só aparecem os museus sem ano. Na consola, o valor 292 está assinalado com o número 3 e os nomes dos três primeiros museus sem ano com o número 4.",
      "A camada filtrada (1) mostra no mapa só os museus sem ano (2). A consola indica 292 elementos (3) e os três primeiros (4)."),
 11: ("Captura de ecrã do QGIS com o painel Ferramentas de processamento aberto à esquerda. A pesquisa reproj mostra o algoritmo Reprojetar camada, assinalado com o número 1. Na consola, a ajuda do algoritmo começa pela linha Reprojetar camada (native:reprojectlayer), assinalada com o número 2, e a lista de parâmetros começa por INPUT, assinalado com o número 3.",
      "O algoritmo na caixa de ferramentas, com o nome traduzido (1), e a ajuda na consola, com o identificador (2) e os parâmetros (3)."),
 12: ("Captura de ecrã do QGIS. No painel Camadas, a nova camada museus_tm06 está assinalada com o número 1. Na consola, o dicionário devolvido pelo algoritmo, com o caminho do ficheiro museus_tm06.gpkg, está assinalado com o número 2, e o código EPSG:3763 com o número 3.",
      "A camada reprojetada no painel Camadas (1), o resultado do algoritmo (2) e o novo sistema de coordenadas (3)."),
 13: ("Captura de ecrã do QGIS. Na consola, a linha 489 Museu Nacional dos Coches NULL está assinalada com o número 1, e o novo valor, 1905, com o número 2. Por cima do mapa, a tabela de atributos da camada museus_tm06, filtrada pelo nome do museu, mostra o valor 1905 no campo ano, assinalado com o número 3.",
      "O ano em falta (1), o valor corrigido na consola (2) e o mesmo valor na tabela de atributos (3)."),
 14: ("Captura de ecrã do QGIS. No painel Camadas, a nova camada museus está assinalada com o número 1. Na consola, a lista dos quatro valores mais frequentes do campo distrito, Lisboa 123, Porto 54, sem distrito 42 e Setúbal 31, está assinalada com o número 2, e o número 42 com o número 3.",
      "A camada com o concelho e o distrito de cada museu (1), os valores mais frequentes do campo distrito (2) e o número de museus sem distrito (3)."),
 15: ("Captura de ecrã do QGIS. No painel Camadas, a nova camada museus do continente está assinalada com o número 1. Na consola, a linha 554 512 está assinalada com o número 2.",
      "A camada só com os museus do continente (1) e o número de elementos antes e depois da extração (2)."),
 16: ("Captura de ecrã do QGIS. No painel Camadas, a nova camada distritos, no topo da lista, está assinalada com o número 1. No mapa, assinalado com o número 2, Portugal continental aparece dividido em 18 polígonos, um por distrito. Na consola, o valor 18 está assinalado com o número 3.",
      "A camada dos distritos (1), desenhada por cima das outras (2), e o número de polígonos (3)."),
 17: ("Captura de ecrã do QGIS com a consola mais alta do que nas figuras anteriores. No painel Camadas, a camada museus por 1.000 km², no fim da lista, está assinalada com o número 1. Na consola, a lista dos 18 distritos, de Lisboa 123 43.7 a Bragança 7 1.1, está assinalada com o número 2, e a linha Total contado: 512 de 512 com o número 3.",
      "A camada com a densidade de museus (1), os distritos ordenados pela densidade (2) e a verificação do total (3)."),
 18: ("Captura de ecrã do QGIS. No painel Camadas, só as camadas museus do continente e museus por 1.000 km² estão visíveis. A legenda da primeira, com uma cor diferente para cada um dos oito tipos de museu, está assinalada com o número 1. No mapa, assinalado com o número 2, Portugal continental aparece com os pontos coloridos por tipo.",
      "A simbologia categorizada no painel Camadas (1) e no mapa (2)."),
 19: ("Captura de ecrã do QGIS. No painel Camadas, a legenda da camada museus por 1.000 km², com cinco classes de cor, de menos de 2,5 a mais de 25, está assinalada com o número 1. No mapa, assinalado com o número 2, os distritos aparecem em tons de vermelho, mais escuros em Lisboa e no Porto e mais claros no interior, com os pontos dos museus por cima.",
      "As cinco classes da simbologia graduada no painel Camadas (1) e o mapa coroplético resultante (2)."),
 20: ("Captura de ecrã do editor de composições do QGIS. No centro, uma página A4 em branco, na vertical, está assinalada com o número 1.",
      "A composição Museus por distrito, com uma página A4 na vertical e ainda sem elementos (1)."),
 21: ("Captura de ecrã do editor de composições do QGIS. Na página, o mapa de Portugal continental, com os distritos coloridos e os pontos dos museus, está assinalado com o número 1.",
      "O mapa acrescentado à composição (1)."),
 22: ("Captura de ecrã do editor de composições do QGIS com a composição completa. No topo, o título Museus no Wikidata por distrito está assinalado com o número 1. À direita do mapa, a legenda com os tipos de museu e as classes de densidade está assinalada com o número 2. Em baixo, a nota sobre a origem dos dados está assinalada com o número 3.",
      "A composição com o título (1), a legenda (2) e a nota sobre a origem dos dados (3)."),
 23: ("Captura de ecrã do QGIS. Na consola, os dois valores True devolvidos pela exportação para PNG e para PDF estão assinalados com os números 1 e 2.",
      "A confirmação das exportações para PNG (1) e para PDF (2)."),
 24: ("Mapa de Portugal continental com o título Museus no Wikidata por distrito. Os 18 distritos estão coloridos em cinco tons de vermelho, conforme o número de museus por 1.000 km². Lisboa tem o tom mais escuro, seguida do Porto e de Braga. Os distritos de Bragança, Vila Real e Évora têm o tom mais claro. Os museus aparecem como pequenos pontos coloridos por tipo. A legenda está à direita e, em baixo, uma nota indica que os dados vêm do Wikidata e da CAOP 2025.",
      "O mapa exportado para PNG."),
 25: ("Captura de ecrã do QGIS. Na consola, os dois comandos devolvem os caminhos /usr, assinalado com o número 1, e /usr/share/qgis, assinalado com o número 2.",
      "Os dois caminhos de uma instalação do QGIS em Linux (1 e 2)."),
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
