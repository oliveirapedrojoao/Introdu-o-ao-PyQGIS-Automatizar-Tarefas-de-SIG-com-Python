---
title: "Introdução ao PyQGIS: Automatizar Tarefas de SIG com Python"
collection: lessons
layout: lesson
authors:
- João Pedro Oliveira
---

{% include toc.html %}

<!-- Nota para a equipa editorial: o código foi testado no QGIS 3.34. Antes da revisão por pares, será testado de novo no QGIS 4.2 LTR, a versão a que a lição se destina. As capturas de ecrã (Figuras 1 a 23 e Figura 25) também foram feitas no QGIS 3.34 e serão substituídas por capturas do QGIS 4.2. -->

## Objetivos da Lição

Nesta lição, vai aprender a usar o PyQGIS, a interface de programação em [Python](https://pt.wikipedia.org/wiki/Python) do QGIS, para trabalhar com dados geográficos nas humanidades. No fim, será capaz de:

* Executar código Python na consola e no editor do QGIS
* Carregar camadas de dados geográficos a partir de ficheiros de [valores separados por vírgulas](https://pt.wikipedia.org/wiki/Comma-separated_values) (CSV) e [GeoPackage](https://en.wikipedia.org/wiki/GeoPackage), tendo em conta o sistema de coordenadas de referência
* Percorrer, contar, filtrar e editar os elementos de uma camada
* Chamar por código algoritmos da caixa de ferramentas Processing, por exemplo para juntar atributos pela localização ou dissolver polígonos
* Calcular um indicador para cada polígono, como o número de museus por 1.000 km²
* Definir a simbologia de uma camada e exportar um mapa nos formatos [Portable Network Graphics](https://pt.wikipedia.org/wiki/Portable_Network_Graphics) (PNG) e [Portable Document Format](https://pt.wikipedia.org/wiki/Portable_Document_Format) (PDF)
* Reunir todos estes passos num script que refaz o mapa numa única execução

Os exemplos usam a localização dos museus de Portugal registados no Wikidata e a divisão do território em concelhos e distritos. Não se trata de um estudo de caso: o objetivo é que possa aplicar os mesmos passos aos seus próprios dados, como arquivos, bibliotecas, monumentos ou acontecimentos com uma localização conhecida.

## Pré-requisitos

Esta lição é de nível intermédio. Pressupõe que já sabe:

* Instalar o QGIS e abrir uma camada pela interface, como se explica na lição [Instalando o QGIS e adicionando camadas](/pt/licoes/qgis-camadas)
* Usar as noções básicas de Python, como variáveis, listas, dicionários e ciclos `for`, apresentadas em [Introdução e instalação do Python](/pt/licoes/introducao-instalacao-python)

Não precisa de instalar o Python à parte: o QGIS traz o seu próprio Python, já preparado para usar o PyQGIS.

### Versão do QGIS

A lição foi escrita para o QGIS 4.2, a primeira versão de [suporte prolongado](https://en.wikipedia.org/wiki/Long-term_support) da série 4, conhecida em inglês como *long-term release* (LTR).[^1] O QGIS 4 passou a usar a versão 6 da biblioteca [Qt](https://pt.wikipedia.org/wiki/Qt), o conjunto de ferramentas com que a interface do programa é construída. Esta mudança tornou incompatível parte do código PyQGIS antigo que ainda circula na internet.

O caso mais comum são as [enumerações](https://en.wikipedia.org/wiki/Enumerated_type), isto é, conjuntos de valores fixos com nome, escritas de forma abreviada. No QGIS 4, escreve-se `QgsLayoutExporter.ExportResult.Success` e não `QgsLayoutExporter.Success`. Todo o código desta lição usa a forma completa, que também funciona nas versões 3.34 e seguintes. Se encontrar um exemplo antigo que falha com um erro do tipo `AttributeError`, verifique se é esse o problema.

## Dados da Lição

Descarregue os dois ficheiros, ou arquivos, seguintes e guarde-os numa pasta chamada `pyqgis-museus`, dentro da sua [pasta pessoal](https://en.wikipedia.org/wiki/Home_directory). No Windows, a pasta pessoal é `C:\Users\<o seu nome>`; no macOS, `/Users/<o seu nome>`; no Linux, `/home/<o seu nome>`.

* [`museus.csv`](/assets/introducao-pyqgis/museus.csv), com 554 museus de Portugal registados no Wikidata
* [`concelhos.gpkg`](/assets/introducao-pyqgis/concelhos.gpkg), com os limites dos 278 concelhos de Portugal continental e o distrito de cada um

O [Wikidata](https://pt.wikipedia.org/wiki/Wikidata) é uma base de dados colaborativa e de acesso livre, mantida pela [Fundação Wikimedia](https://pt.wikipedia.org/wiki/Funda%C3%A7%C3%A3o_Wikimedia), a mesma organização que gere a Wikipédia. Os seus dados estão em [domínio público](https://pt.wikipedia.org/wiki/Dom%C3%ADnio_p%C3%BAblico), sob a licença [Creative Commons Zero](https://creativecommons.org/publicdomain/zero/1.0/deed.pt) (CC0).

Os limites administrativos vêm da Carta Administrativa Oficial de Portugal (CAOP) de 2025, publicada pela [Direção-Geral do Território](https://www.dgterritorio.gov.pt/cartografia/cartografia-tematica/caop) (DGT), o organismo público português responsável pela cartografia oficial. Um [concelho](https://pt.wikipedia.org/wiki/Concelho) é a unidade administrativa portuguesa a que no Brasil se chamaria município, e divide-se em [freguesias](https://pt.wikipedia.org/wiki/Freguesia). Os concelhos de [Portugal continental](https://pt.wikipedia.org/wiki/Portugal_Continental), a parte do território português situada na [Península Ibérica](https://pt.wikipedia.org/wiki/Pen%C3%ADnsula_Ib%C3%A9rica), agrupam-se em 18 [distritos](https://pt.wikipedia.org/wiki/Distritos_de_Portugal). Os arquipélagos dos [Açores](https://pt.wikipedia.org/wiki/A%C3%A7ores) e da [Madeira](https://pt.wikipedia.org/wiki/Regi%C3%A3o_Aut%C3%B3noma_da_Madeira), no oceano Atlântico, são regiões autónomas e não têm distritos.

O ficheiro `museus.csv` é uma tabela em formato CSV, com uma linha por museu e os campos descritos na Tabela 1.

<div class="table-wrapper" markdown="block">

| Campo | Conteúdo |
| --- | --- |
| `wikidata_id` | Identificador do museu no Wikidata, por exemplo Q1659559 |
| `nome` | Nome do museu |
| `tipo` | Uma de oito categorias, como `arte`, `casa-museu` ou `geral` |
| `ano` | Ano de fundação ou de abertura, quando é conhecido |
| `lugar` | Unidade administrativa indicada no Wikidata, que pode ser um concelho ou uma freguesia |
| `longitude`, `latitude` | Coordenadas do museu, em graus decimais |

</div>

Tabela 1: Campos do ficheiro `museus.csv`.

Os campos `tipo`, `ano` e `lugar` têm limitações, às quais voltaremos ao longo da lição. São as limitações de qualquer fonte reunida por muitas pessoas, ao longo do tempo, com critérios diferentes.

O ficheiro `concelhos.gpkg` está no formato GeoPackage, uma base de dados num único ficheiro que pode guardar várias camadas. Este contém uma camada, `concelhos`, com quatro campos: `dtmn`, o código do concelho, `concelho`, `distrito` e `area_ha`, a área em [hectares](https://pt.wikipedia.org/wiki/Hectare).

O Apêndice 1 explica como os dados foram obtidos e preparados. Junto dos dados encontra também o script completo da lição, [`mapa_museus.py`](/assets/introducao-pyqgis/mapa_museus.py).

## O Que É o PyQGIS

O [QGIS](https://qgis.org) é um [sistema de informação geográfica](https://pt.wikipedia.org/wiki/Sistema_de_informa%C3%A7%C3%A3o_geogr%C3%A1fica) (SIG) livre e de código aberto.[^2] A maior parte das pessoas usa-o através da [interface gráfica](https://pt.wikipedia.org/wiki/Interface_gr%C3%A1fica_do_utilizador), feita de menus, botões e janelas. Por trás dessa interface está uma [biblioteca](https://pt.wikipedia.org/wiki/Biblioteca_(computa%C3%A7%C3%A3o)) escrita na linguagem [C++](https://pt.wikipedia.org/wiki/C%2B%2B), que o QGIS disponibiliza também em Python. É a essa [interface de programação de aplicações](https://pt.wikipedia.org/wiki/Interface_de_programa%C3%A7%C3%A3o_de_aplica%C3%A7%C3%B5es) (API) que se chama PyQGIS.

Quase tudo o que faz na interface pode ser feito com código, o que traz três vantagens a quem investiga:

* **Repetição:** uma operação feita sobre uma camada pode ser repetida sobre cem sem esforço adicional
* **Registo:** um [script](https://pt.wikipedia.org/wiki/Linguagem_de_script) guarda cada decisão, como o filtro usado, o sistema de coordenadas ou as classes do mapa
* **Reprodutibilidade:** se os dados mudarem, basta executar o script de novo para obter o mapa atualizado

O PyQGIS segue o modelo da [programação orientada a objetos](https://pt.wikipedia.org/wiki/Programa%C3%A7%C3%A3o_orientada_a_objetos). Vai trabalhar com [classes](https://pt.wikipedia.org/wiki/Classe_(programa%C3%A7%C3%A3o)), como `QgsVectorLayer`, que representa uma camada vetorial, ou `QgsProject`, que representa o projeto aberto. Cada classe tem [métodos](https://pt.wikipedia.org/wiki/M%C3%A9todo_(programa%C3%A7%C3%A3o)), que são as ações que um objeto dessa classe sabe fazer: `camada.featureCount()`, por exemplo, devolve o número de elementos de uma camada. Os nomes das classes começam sempre por `Qgs`. Uma [camada vetorial](https://en.wikipedia.org/wiki/GIS_file_format#Vector) guarda pontos, linhas ou polígonos, cada um com uma tabela de atributos associada.

A documentação de referência é a [API PyQGIS](https://qgis.org/pyqgis/), que descreve todas as classes e métodos, e o [PyQGIS Developer Cookbook](https://docs.qgis.org/latest/pt_PT/docs/pyqgis_developer_cookbook/index.html), um guia prático. Ambos estão organizados por versão do QGIS: quando surgirem versões novas, procure a documentação que corresponde à sua.

## Abrir a Consola e o Editor de Python

Abra o QGIS com um projeto vazio e abra a consola de Python, também chamada console. Uma consola é um [ambiente interativo](https://pt.wikipedia.org/wiki/REPL) onde escreve uma instrução, a executa e vê logo o resultado. No QGIS 4.2, a consola abre-se a partir do menu de complementos ou com o [atalho de teclado](https://pt.wikipedia.org/wiki/Atalho_de_teclado) Ctrl+Alt+P. Se a sua versão for diferente, a [página da documentação do QGIS sobre a consola de Python](https://docs.qgis.org/latest/pt_PT/docs/user_manual/plugins/python_console.html) explica como a abrir.

Para código com várias linhas, use o editor que acompanha a consola, onde pode escrever, guardar e executar scripts inteiros. A mesma página da documentação descreve como mostrar o editor e como executar o código que nele escreve. A Figura 1 mostra a consola e o editor abertos lado a lado.

{% include figure.html filename="introducao-pyqgis-01.png" alt="Captura de ecrã da janela do QGIS com um projeto vazio. Na parte inferior, o painel da consola de Python está dividido em duas zonas, contornadas a azul. À esquerda, com o número 1, a consola mostra dois comandos e o resultado EPSG:4326. À direita, com o número 2, o editor mostra um script de cinco linhas guardado no ficheiro primeiros_comandos.py." caption="Figura 1: A consola de Python (1) e o editor (2) abertos na parte inferior da janela do QGIS." %}

Pode usar qualquer dos dois para seguir a lição. Os blocos de código estão pensados para serem executados pela ordem em que aparecem, porque cada um usa variáveis criadas nos anteriores. As capturas de ecrã desta lição mostram a consola. Nela, uma instrução que devolve um valor mostra-o logo a seguir, mesmo sem `print()`, por isso as capturas incluem algumas linhas que não aparecem nos resultados indicados no texto.

Ao abrir, a consola importa as classes principais do PyQGIS e um objeto chamado `iface`, que representa a própria janela do QGIS. Por isso, nos blocos seguintes, não vai ver instruções `import` para as classes `Qgs…`. No script final, que pode correr fora da consola, essas importações aparecem por extenso.

## Primeiros Comandos

Comece por perguntar ao QGIS que versão está a usar e qual é o sistema de coordenadas do projeto:

```python
projeto = QgsProject.instance()
print(Qgis.version())
print(projeto.crs().authid())
```

O resultado deve ser semelhante a este:

```
4.2.3-…
EPSG:4326
```

`QgsProject.instance()` devolve o projeto aberto, que é sempre um e só um. `EPSG:4326` é o código do [World Geodetic System 1984](https://pt.wikipedia.org/wiki/WGS_84) (WGS 84), o sistema de coordenadas em graus que usam os telemóveis, ou celulares, e o Wikidata. Os códigos EPSG foram criados pelo European Petroleum Survey Group (EPSG) e são hoje mantidos pela [International Association of Oil & Gas Producers](https://en.wikipedia.org/wiki/International_Association_of_Oil_%26_Gas_Producers) (IOGP), que atribui um número a cada [sistema de referência espacial](https://en.wikipedia.org/wiki/Spatial_reference_system). A Figura 2 mostra o resultado na consola. O código do sistema de coordenadas do projeto aparece também na barra de estado do QGIS.

{% include figure.html filename="introducao-pyqgis-02.png" alt="Captura de ecrã do QGIS com um projeto vazio. Na consola de Python, os três comandos devolvem o número da versão do QGIS e o código EPSG:4326, assinalados com o número 1. Na barra de estado, no canto inferior direito, o mesmo código EPSG:4326 está assinalado com o número 2." caption="Figura 2: A consola mostra a versão do QGIS e o sistema de coordenadas do projeto (1). O mesmo código aparece na barra de estado (2)." %}

Indique agora onde guardou os dados. O módulo [`pathlib`](https://docs.python.org/pt-br/3/library/pathlib.html) do Python constrói caminhos que funcionam em qualquer [sistema operativo](https://pt.wikipedia.org/wiki/Sistema_operativo), ou operacional:

```python
from pathlib import Path

pasta = Path.home() / "pyqgis-museus"
print(pasta)
print(pasta.exists())
```

O primeiro resultado é o caminho completo da pasta e o segundo diz se ela existe (Figura 3). Se o segundo resultado for `False`, a pasta não está onde o código espera. Corrija o caminho na variável `pasta` antes de continuar.

{% include figure.html filename="introducao-pyqgis-03.png" alt="Captura de ecrã do QGIS. Na consola de Python, o código do módulo pathlib devolve o caminho /home/utilizador/pyqgis-museus e o valor True, assinalados com o número 1." caption="Figura 3: O caminho da pasta de dados e a confirmação de que a pasta existe (1)." %}

## Carregar Camadas

O PyQGIS lê cada formato de dados através de um *fornecedor de dados*, o componente do QGIS que sabe abrir esse tipo de ficheiro. Nesta secção, vai usar dois: um para o CSV e outro para o GeoPackage.

### Uma Camada de Pontos a Partir de um Ficheiro CSV

Para transformar o CSV numa camada de pontos, o QGIS usa o fornecedor *delimitedtext*. As instruções de leitura vão num [identificador uniforme de recurso](https://pt.wikipedia.org/wiki/URI) (URI), um endereço que junta o caminho do ficheiro e uma lista de parâmetros, separados do caminho pelo sinal `?`:

```python
caminho_csv = pasta / "museus.csv"
uri = (
    f"{caminho_csv.as_uri()}?type=csv&delimiter=,"
    "&xField=longitude&yField=latitude&crs=EPSG:4326"
    "&detectTypes=yes&encoding=UTF-8"
)
museus = QgsVectorLayer(uri, "museus (CSV)", "delimitedtext")
print(museus.isValid())
QgsProject.instance().addMapLayer(museus)
```

Cada parâmetro do URI tem uma função:

* `type=csv&delimiter=,` indica que o ficheiro usa vírgulas para separar os campos
* `xField` e `yField` indicam os campos que têm a longitude e a latitude
* `crs=EPSG:4326` declara o sistema de coordenadas dessas colunas
* `detectTypes=yes` pede ao QGIS que reconheça números e texto, em vez de tratar tudo como texto
* `encoding=UTF-8` garante que os acentos são lidos corretamente, porque indica a [codificação de caracteres](https://pt.wikipedia.org/wiki/Codifica%C3%A7%C3%A3o_de_caracteres) [UTF-8](https://pt.wikipedia.org/wiki/UTF-8)

O método `as_uri()` converte o caminho num endereço do tipo `file:///…`, com as barras e os espaços tratados como o QGIS espera, tanto no Windows como no macOS e no Linux.

`isValid()` deve devolver `True`. Se devolver `False`, o problema está quase sempre no caminho ou num nome de campo mal escrito. A última linha acrescenta a camada ao projeto, e os pontos aparecem no mapa, como mostra a Figura 4. Os pontos mais afastados, à esquerda e em baixo, são os museus dos Açores e da Madeira.

{% include figure.html filename="introducao-pyqgis-04.png" alt="Captura de ecrã do QGIS depois de carregar o ficheiro CSV. No painel Camadas, a camada museus (CSV) está assinalada com o número 1. No mapa, assinalado com o número 2, os pontos vermelhos dos museus desenham a forma de Portugal continental, à direita, e os arquipélagos dos Açores e da Madeira, à esquerda e em baixo. Na consola, o resultado True está assinalado com o número 3." caption="Figura 4: A camada de pontos no painel Camadas (1) e no mapa (2). A consola confirma que a camada é válida (3)." %}

### Uma Camada de Polígonos a Partir de um GeoPackage

Os ficheiros GeoPackage abrem-se com o fornecedor `ogr`, que usa a biblioteca [Geospatial Data Abstraction Library](https://en.wikipedia.org/wiki/GDAL) (GDAL) para ler dezenas de formatos geográficos. Como um GeoPackage pode ter várias camadas, indica-se o nome da camada depois de `|layername=`:

```python
caminho_gpkg = pasta / "concelhos.gpkg"
concelhos = QgsVectorLayer(
    f"{caminho_gpkg}|layername=concelhos", "concelhos", "ogr"
)
print(concelhos.isValid())
QgsProject.instance().addMapLayer(concelhos, False)
QgsProject.instance().layerTreeRoot().addLayer(concelhos)
```

Uma camada nova fica, por omissão, por cima das que já existem, e os polígonos dos concelhos esconderiam os pontos. Por isso, o segundo argumento de `addMapLayer()`, `False`, acrescenta a camada ao projeto sem a pôr na lista de camadas, e `layerTreeRoot().addLayer()` coloca-a no fim dessa lista, ou seja, por baixo dos pontos. A Figura 5 mostra o resultado.

{% include figure.html filename="introducao-pyqgis-05.png" alt="Captura de ecrã do QGIS com duas camadas. No painel Camadas, a camada concelhos, por baixo de museus (CSV), está assinalada com o número 1. No mapa, assinalado com o número 2, os polígonos cinzentos dos concelhos de Portugal continental aparecem por baixo dos pontos vermelhos." caption="Figura 5: A camada dos concelhos fica no fim da lista de camadas (1) e, por isso, é desenhada por baixo dos pontos (2)." %}

### Sistemas de Coordenadas de Referência

Veja quantos elementos tem cada camada, em que sistema de coordenadas está e que campos tem:

```python
for camada in (museus, concelhos):
    print(camada.name(), camada.featureCount(), camada.crs().authid())

for campo in museus.fields():
    print(campo.name(), campo.typeName())
```

```
museus (CSV) 554 EPSG:4326
concelhos 278 EPSG:3763
wikidata_id text
nome text
tipo text
ano integer
lugar text
longitude double
latitude double
```

As duas camadas não estão no mesmo sistema. Os pontos estão em WGS 84, com coordenadas em graus. Os concelhos estão em [ETRS89 / PT-TM06](https://epsg.io/3763), código EPSG:3763, o sistema oficial de Portugal continental. Este sistema assenta no [European Terrestrial Reference System 1989](https://en.wikipedia.org/wiki/European_Terrestrial_Reference_System_1989) (ETRS89) e usa uma [projeção transversa de Mercator](https://pt.wikipedia.org/wiki/Proje%C3%A7%C3%A3o_transversa_de_Mercator), que mede as coordenadas em metros. Uma [projeção cartográfica](https://pt.wikipedia.org/wiki/Proje%C3%A7%C3%A3o_cartogr%C3%A1fica) é a regra matemática que passa a superfície curva da Terra para um plano.

O QGIS consegue desenhar as duas camadas juntas porque converte as coordenadas no momento de desenhar. Para fazer [análises espaciais](https://pt.wikipedia.org/wiki/An%C3%A1lise_espacial), como medir áreas ou contar pontos dentro de polígonos, é mais seguro pôr todas as camadas no mesmo sistema, como fará mais à frente. Na Figura 6, a barra de estado indica o sistema do projeto, EPSG:4326, em que o mapa é desenhado.

{% include figure.html filename="introducao-pyqgis-06.png" alt="Captura de ecrã do QGIS. Na consola, as linhas museus (CSV) 554 EPSG:4326 e concelhos 278 EPSG:3763 estão assinaladas com o número 1, e a lista dos sete campos da camada de pontos, de wikidata_id a latitude, com o número 2. Na barra de estado, o código EPSG:4326 está assinalado com o número 3." caption="Figura 6: O número de elementos e o sistema de coordenadas de cada camada (1), os campos da camada de pontos (2) e o sistema do projeto na barra de estado (3)." %}

## Ler e Filtrar Elementos

Cada linha de uma camada é um *elemento*, representado pela classe `QgsFeature`, com [atributos](https://pt.wikipedia.org/wiki/Atributo_(computa%C3%A7%C3%A3o)) e uma geometria. Esta secção mostra como ler os elementos, resumi-los e escolher só alguns.

### Percorrer Elementos

O método `getFeatures()` devolve os elementos um a um. Para ver só os três primeiros, use a função [`islice`](https://docs.python.org/pt-br/3/library/itertools.html#itertools.islice), do módulo `itertools`:

```python
from itertools import islice

for elemento in islice(museus.getFeatures(), 3):
    ponto = elemento.geometry().asPoint()
    print(elemento["nome"], "|", elemento["tipo"], "|", elemento["ano"])
    print("   ", ponto.x(), ponto.y(), elemento["lugar"][:50])
```

```
Adega em Alcobaça | geral | NULL
    -8.9654 39.54774 Alcobaça e Vestiaria
Agromuseu Municipal Dona Julinha | geral | NULL
    -8.8407 39.83104 Souto da Carpalhosa e Ortigosa
Alfândega Nova (Porto) | geral | NULL
    -8.62162 41.14308 Cedofeita, Santo Ildefonso, Sé, Miragaia, São Nico
```

Os atributos leem-se como num [dicionário](https://docs.python.org/pt-br/3/tutorial/datastructures.html#dictionaries) do Python, pelo nome do campo. O índice `[:50]` corta o lugar aos 50 caracteres, para que as linhas não fiquem demasiado longas. A geometria de um ponto converte-se em coordenadas com `asPoint()`. `NULL` é o [valor nulo](https://pt.wikipedia.org/wiki/Null_(SQL)), que o PyQGIS usa para um atributo vazio: nenhum destes três museus tem ano no Wikidata.

Repare também no campo `lugar`. Nos três casos, é o nome de uma freguesia e não de um concelho. Mais à frente, vai atribuir a cada museu o concelho e o distrito a partir da sua localização, para que todos fiquem ao mesmo nível. A Figura 7 mostra o resultado na consola.

{% include figure.html filename="introducao-pyqgis-07.png" alt="Captura de ecrã do QGIS. Na consola, seis linhas assinaladas com o número 1 mostram o nome, o tipo, o ano, as coordenadas e o lugar dos três primeiros museus: Adega em Alcobaça, Agromuseu Municipal Dona Julinha e Alfândega Nova (Porto), todos com o ano NULL." caption="Figura 7: Os atributos e as coordenadas dos três primeiros museus da camada (1)." %}

### Contar Valores

Juntando `getFeatures()` à classe [`Counter`](https://docs.python.org/pt-br/3/library/collections.html#collections.Counter), do Python, obtém um resumo rápido de qualquer campo. O método `most_common()` devolve os valores do mais frequente para o menos frequente:

```python
from collections import Counter

por_tipo = Counter(e["tipo"] for e in museus.getFeatures())
for tipo, n in por_tipo.most_common():
    print(tipo, n)
```

```
geral 258
arte 63
religião 50
casa-museu 45
ciência e técnica 43
arqueologia e história 35
etnografia 32
centro de interpretação 28
```

Quase metade dos museus fica na categoria `geral`, porque o Wikidata regista a maioria apenas como "museu", sem indicar o tema. O Apêndice 1 explica como as categorias foram atribuídas a partir dos tipos do Wikidata e dos nomes dos museus. Este resumo, visível na Figura 8, já diz muito sobre a fonte.

{% include figure.html filename="introducao-pyqgis-08.png" alt="Captura de ecrã do QGIS. Na consola, oito linhas assinaladas com o número 1 mostram o número de museus de cada tipo, de geral 258 a centro de interpretação 28." caption="Figura 8: O número de museus de cada tipo, do mais frequente para o menos frequente (1)." %}

### Filtrar com Expressões

Para obter só os elementos que cumprem uma condição, use um pedido, representado pela classe `QgsFeatureRequest`, com uma [expressão do QGIS](https://docs.qgis.org/latest/pt_PT/docs/user_manual/expressions/expression.html). As expressões usam a mesma sintaxe da calculadora de campos da interface: nomes de campos entre aspas duplas e texto entre aspas simples. Como a expressão é, ela própria, uma [cadeia de caracteres](https://pt.wikipedia.org/wiki/Cadeia_de_caracteres) de Python, as aspas duplas internas levam antes uma barra invertida, assim: `\"`.

Por exemplo, os museus cujo nome começa por "Museu Nacional". O operador `LIKE` compara texto com um padrão, e o sinal `%` representa qualquer sequência de caracteres:

```python
expressao = "\"nome\" LIKE 'Museu Nacional%'"
pedido = QgsFeatureRequest().setFilterExpression(expressao)

for elemento in museus.getFeatures(pedido):
    print(elemento["nome"])
```

```
Museu Nacional da Imprensa, Jornais e Artes Gráficas
Museu Nacional da Música
Museu Nacional de Arqueologia
Museu Nacional de Arte Antiga
Museu Nacional de Arte Contemporânea - Museu do Chiado
Museu Nacional de Conímbriga
Museu Nacional de Etnologia
Museu Nacional de História Natural e da Ciência
Museu Nacional de Machado de Castro
Museu Nacional de Soares dos Reis
Museu Nacional do Azulejo
Museu Nacional do Teatro e da Dança
Museu Nacional do Traje
Museu Nacional dos Coches
Museu Nacional Ferroviário
Museu Nacional Frei Manuel do Cenáculo
Museu Nacional Grão Vasco
```

A expressão devolve 17 museus (Figura 9). O nome, porém, não diz quem gere cada museu. O Wikidata só indica a entidade gestora de uma pequena parte dos museus portugueses, por isso estes dados não permitem distinguir, com segurança, os museus que dependem do Estado dos museus municipais ou privados.

{% include figure.html filename="introducao-pyqgis-09.png" alt="Captura de ecrã do QGIS com a consola mais alta do que nas figuras anteriores. Na consola, assinalada com o número 1, uma lista de 17 nomes começados por Museu Nacional, do Museu Nacional da Imprensa, Jornais e Artes Gráficas ao Museu Nacional Grão Vasco." caption="Figura 9: Os 17 museus cujo nome começa por Museu Nacional (1)." %}

### Filtrar a Camada Inteira

Um `QgsFeatureRequest` filtra uma leitura. Para filtrar a própria camada, de modo que o mapa e todas as operações seguintes só vejam parte dos elementos, use `setSubsetString()`. Veja quantos museus não têm ano:

```python
museus.setSubsetString("\"ano\" IS NULL")
print(museus.featureCount())

for elemento in islice(museus.getFeatures(), 3):
    print(elemento["nome"], elemento["ano"])

museus.setSubsetString("")
print(museus.featureCount())
```

```
292
Adega em Alcobaça NULL
Agromuseu Municipal Dona Julinha NULL
Alfândega Nova (Porto) NULL
554
```

O operador `IS NULL` escolhe os elementos sem valor num campo. Mais de metade dos registos, 292 de 554, não tem ano de fundação nem de abertura. Qualquer análise cronológica feita com estes dados descreveria só uma parte dos museus. A última instrução, `setSubsetString("")`, retira o filtro. A Figura 10 mostra o QGIS antes dessa última instrução, com o filtro ativo.

{% include figure.html filename="introducao-pyqgis-10.png" alt="Captura de ecrã do QGIS com a camada de pontos filtrada. No painel Camadas, a camada museus (CSV), com o ícone de filtro, está assinalada com o número 1. No mapa, assinalado com o número 2, só aparecem os museus sem ano. Na consola, o valor 292 está assinalado com o número 3 e os nomes dos três primeiros museus sem ano com o número 4." caption="Figura 10: A camada filtrada (1) mostra no mapa só os museus sem ano (2). A consola indica 292 elementos (3) e os três primeiros (4)." %}

## Usar a Caixa de Ferramentas Processing

A [caixa de ferramentas Processing](https://docs.qgis.org/latest/pt_PT/docs/user_manual/processing/index.html) reúne centenas de algoritmos para reprojetar, recortar, juntar, contar e calcular. Todos se chamam em Python da mesma maneira, com a função `processing.run()`, um identificador e um dicionário de parâmetros.

### Encontrar um Algoritmo e os Seus Parâmetros

Os nomes dos algoritmos aparecem traduzidos na interface, mas os identificadores e os parâmetros estão sempre em inglês. Há duas maneiras de os encontrar:

* Executar o algoritmo uma vez pela interface e consultar o histórico do Processing, que mostra a instrução `processing.run()` equivalente
* Pedir a ajuda do algoritmo na consola, como no bloco seguinte

```python
from qgis import processing

processing.algorithmHelp("native:reprojectlayer")
```

A ajuda lista os parâmetros de entrada, como `INPUT`, `TARGET_CRS` e `OUTPUT`, e os tipos de valor que cada um aceita. Na Figura 11, a caixa de ferramentas mostra o algoritmo com o nome traduzido, e a ajuda, na consola, mostra o identificador e os parâmetros.

{% include figure.html filename="introducao-pyqgis-11.png" alt="Captura de ecrã do QGIS com o painel Ferramentas de processamento aberto à esquerda. A pesquisa reproj mostra o algoritmo Reprojetar camada, assinalado com o número 1. Na consola, a ajuda do algoritmo começa pela linha Reprojetar camada (native:reprojectlayer), assinalada com o número 2, e a lista de parâmetros começa por INPUT, assinalado com o número 3." caption="Figura 11: O algoritmo na caixa de ferramentas, com o nome traduzido (1), e a ajuda na consola, com o identificador (2) e os parâmetros (3)." %}

### Reprojetar e Criar uma Cópia Editável

As camadas lidas de um CSV não podem ser editadas no QGIS, porque o fornecedor *delimitedtext* só lê. Vai, por isso, reprojetar os pontos para PT-TM06 e, no mesmo passo, guardá-los num GeoPackage, que pode ser editado:

```python
resultado = processing.run(
    "native:reprojectlayer",
    {
        "INPUT": museus,
        "TARGET_CRS": QgsCoordinateReferenceSystem("EPSG:3763"),
        "OUTPUT": str(pasta / "museus_tm06.gpkg"),
    },
)
print(resultado)

museus_tm06 = QgsVectorLayer(resultado["OUTPUT"], "museus_tm06", "ogr")
QgsProject.instance().addMapLayer(museus_tm06)
print(museus_tm06.crs().authid())
```

```
{'OUTPUT': '/home/…/pyqgis-museus/museus_tm06.gpkg'}
EPSG:3763
```

`processing.run()` devolve um dicionário com os resultados. Quando a saída é um ficheiro, `resultado["OUTPUT"]` é o caminho para esse ficheiro, que depois abre como qualquer outra camada. Se executar o bloco de novo, o ficheiro é substituído. A Figura 12 mostra a camada nova e o resultado na consola.

{% include figure.html filename="introducao-pyqgis-12.png" alt="Captura de ecrã do QGIS. No painel Camadas, a nova camada museus_tm06 está assinalada com o número 1. Na consola, o dicionário devolvido pelo algoritmo, com o caminho do ficheiro museus_tm06.gpkg, está assinalado com o número 2, e o código EPSG:3763 com o número 3." caption="Figura 12: A camada reprojetada no painel Camadas (1), o resultado do algoritmo (2) e o novo sistema de coordenadas (3)." %}

## Editar Dados

Os dados herdados de outra fonte têm lacunas. O Museu Nacional dos Coches, em Lisboa, aparece sem ano, embora a data de abertura seja bem conhecida: o museu foi inaugurado em 1905, por iniciativa da rainha D. Amélia.[^3]

Para corrigir o valor, encontre o elemento e altere-o dentro de um bloco [`with`](https://docs.python.org/pt-br/3/reference/compound_stmts.html#the-with-statement):

```python
pedido = QgsFeatureRequest().setFilterExpression(
    "\"nome\" = 'Museu Nacional dos Coches'"
)
elemento = next(museus_tm06.getFeatures(pedido))
print(elemento.id(), elemento["nome"], elemento["ano"])

with edit(museus_tm06):
    elemento["ano"] = 1905
    museus_tm06.updateFeature(elemento)

print(next(museus_tm06.getFeatures(pedido))["ano"])
```

```
489 Museu Nacional dos Coches NULL
1905
```

O bloco `with edit(camada):` abre a camada para edição e, no fim, grava as alterações. Se ocorrer um erro dentro do bloco, as alterações são anuladas e a camada fica como estava. Cada alteração tem de ser confirmada com `updateFeature()`. Na Figura 13, a tabela de atributos, aberta à parte e filtrada com a mesma expressão, já mostra o ano corrigido.

{% include figure.html filename="introducao-pyqgis-13.png" alt="Captura de ecrã do QGIS. Na consola, a linha 489 Museu Nacional dos Coches NULL está assinalada com o número 1, e o novo valor, 1905, com o número 2. Por cima do mapa, a tabela de atributos da camada museus_tm06, filtrada pelo nome do museu, mostra o valor 1905 no campo ano, assinalado com o número 3." caption="Figura 13: O ano em falta (1), o valor corrigido na consola (2) e o mesmo valor na tabela de atributos (3)." %}

Num projeto de investigação, guarde também a razão de cada correção, por exemplo num comentário no script. É isso que permite a outra pessoa verificar o que mudou nos dados e porquê.

## Juntar Atributos pela Localização

Para contar museus por distrito, cada museu precisa de um campo com o distrito, igual para todos. O campo `lugar` não serve, porque indica umas vezes o concelho e outras a freguesia. Em vez de corrigir os nomes à mão, use a geometria. O algoritmo `native:joinattributesbylocation` acrescenta a cada ponto os atributos do polígono onde ele está:

```python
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
```

```
[('Lisboa', 123), ('Porto', 54), ('(sem distrito)', 42), ('Setúbal', 31)]
42
```

Os parâmetros dizem o que juntar e como:

* `INPUT` é a camada que recebe os atributos e `JOIN` a camada de onde eles vêm
* `PREDICATE` é a relação espacial que tem de existir entre os elementos, e o código 5 quer dizer "está dentro de"
* `JOIN_FIELDS` escolhe os campos a copiar
* `METHOD` com o valor 1 copia só os atributos do primeiro polígono encontrado, o que basta, porque cada ponto está dentro de um único concelho

A ajuda do algoritmo, que pode consultar com `processing.algorithmHelp()`, lista os outros códigos possíveis. Na lista `nomes`, a expressão `e["distrito"] or "(sem distrito)"` substitui os valores nulos por um texto, para que a contagem os mostre.

Os 42 museus sem distrito ficam nos Açores e na Madeira. Como a camada `concelhos` só cobre o continente, os seus pontos não caem em nenhum polígono. A Figura 14 mostra a camada nova e a contagem na consola.

{% include figure.html filename="introducao-pyqgis-14.png" alt="Captura de ecrã do QGIS. No painel Camadas, a nova camada museus está assinalada com o número 1. Na consola, a lista dos quatro valores mais frequentes do campo distrito, Lisboa 123, Porto 54, sem distrito 42 e Setúbal 31, está assinalada com o número 2, e o número 42 com o número 3." caption="Figura 14: A camada com o concelho e o distrito de cada museu (1), os valores mais frequentes do campo distrito (2) e o número de museus sem distrito (3)." %}

## Separar os Museus do Continente

Como os arquipélagos não têm distritos, o mapa por distrito só pode incluir os museus do continente. O algoritmo `native:extractbyexpression` cria uma camada nova só com os elementos que cumprem uma expressão:

```python
resultado = processing.run(
    "native:extractbyexpression",
    {
        "INPUT": museus_local,
        "EXPRESSION": "\"distrito\" IS NOT NULL",
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)
continente = resultado["OUTPUT"]
continente.setName("museus do continente")
QgsProject.instance().addMapLayer(continente)
print(museus_local.featureCount(), continente.featureCount())
```

```
554 512
```

Ficam 512 dos 554 museus (Figura 15). Para estudar os Açores e a Madeira, pode descarregar da DGT as camadas da CAOP de cada arquipélago e repetir os mesmos passos, por concelho ou por ilha.

{% include figure.html filename="introducao-pyqgis-15.png" alt="Captura de ecrã do QGIS. No painel Camadas, a nova camada museus do continente está assinalada com o número 1. Na consola, a linha 554 512 está assinalada com o número 2." caption="Figura 15: A camada só com os museus do continente (1) e o número de elementos antes e depois da extração (2)." %}

## Dissolver Concelhos em Distritos

A camada `concelhos` não tem os distritos como polígonos, mas tem o nome do distrito de cada concelho. O algoritmo `native:dissolve` junta num só polígono todos os elementos que partilham o mesmo valor num campo:

```python
resultado = processing.run(
    "native:dissolve",
    {
        "INPUT": concelhos,
        "FIELD": ["distrito"],
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)
distritos = resultado["OUTPUT"]
distritos.setName("distritos")
QgsProject.instance().addMapLayer(distritos)
print(distritos.featureCount())
```

```
18
```

O resultado tem 18 polígonos, um por distrito. As duas linhas antes do `print()` dão um nome à camada nova e acrescentam-na ao projeto, por cima das outras, para que possa ver o resultado (Figura 16).

{% include figure.html filename="introducao-pyqgis-16.png" alt="Captura de ecrã do QGIS. No painel Camadas, a nova camada distritos, no topo da lista, está assinalada com o número 1. No mapa, assinalado com o número 2, Portugal continental aparece dividido em 18 polígonos, um por distrito. Na consola, o valor 18 está assinalado com o número 3." caption="Figura 16: A camada dos distritos (1), desenhada por cima das outras (2), e o número de polígonos (3)." %}

Os outros campos ficam com os valores de um dos concelhos de cada distrito, por isso só o campo `distrito` tem significado na camada nova. A CAOP também publica uma camada de distritos já pronta, mas dissolver os concelhos mostra como agregar quaisquer polígonos por um atributo comum.

## Contar Museus por Distrito

O algoritmo `native:countpointsinpolygon` conta, para cada polígono, os pontos que caem dentro dele, e grava o resultado num campo novo:

```python
resultado = processing.run(
    "native:countpointsinpolygon",
    {
        "POLYGONS": distritos,
        "POINTS": continente,
        "FIELD": "n_museus",
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)
contados = resultado["OUTPUT"]
```

A camada `contados` é temporária. No passo seguinte, vai acrescentar-lhe um indicador e guardá-la num ficheiro.

## Criar um Campo Calculado

O número de museus de cada distrito depende, em parte, do tamanho do distrito. Para comparar distritos de tamanhos diferentes, calcule a densidade, ou seja, o número de museus por 1.000 km². O algoritmo `native:fieldcalculator` cria um campo novo a partir de uma expressão do QGIS:

```python
resultado = processing.run(
    "native:fieldcalculator",
    {
        "INPUT": contados,
        "FIELD_NAME": "por_1000_km2",
        "FIELD_TYPE": 0,
        "FIELD_PRECISION": 1,
        "FORMULA": "\"n_museus\" / ($area / 1000000000)",
        "OUTPUT": str(pasta / "distritos_museus.gpkg"),
    },
)
por_distrito = QgsVectorLayer(
    resultado["OUTPUT"], "museus por 1.000 km²", "ogr"
)
QgsProject.instance().addMapLayer(por_distrito, False)
QgsProject.instance().layerTreeRoot().addLayer(por_distrito)
```

Na expressão, `$area` devolve a área de cada polígono nas unidades do sistema de coordenadas da camada. Em PT-TM06, essas unidades são metros quadrados, e 1.000 km² correspondem a 1.000.000.000 m². `FIELD_TYPE` indica o tipo do campo novo, e o valor 0 corresponde a números decimais. `FIELD_PRECISION` indica o número de casas decimais. Tal como os concelhos, a camada nova vai para o fim da lista de camadas, por baixo dos pontos.

Para ver o resultado, leia os distritos ordenados da densidade mais alta para a mais baixa. O método `addOrderBy()` ordena a leitura, e o segundo argumento, `False`, pede a ordem decrescente:

```python
pedido = QgsFeatureRequest()
pedido.addOrderBy("por_1000_km2", False)

total = 0
for distrito in por_distrito.getFeatures(pedido):
    n = int(distrito["n_museus"])
    print(distrito["distrito"], n, round(distrito["por_1000_km2"], 1))
    total += n

print("Total contado:", total, "de", continente.featureCount())
```

```
Lisboa 123 43.7
Porto 54 23.2
Braga 27 10.0
Leiria 27 7.7
Viana do Castelo 17 7.7
Aveiro 21 7.5
Setúbal 31 5.9
Faro 29 5.8
Coimbra 21 5.3
Santarém 26 3.9
Guarda 21 3.8
Portalegre 22 3.6
Beja 29 2.8
Castelo Branco 18 2.7
Viseu 13 2.6
Évora 18 2.4
Vila Real 8 1.9
Bragança 7 1.1
Total contado: 512 de 512
```

O algoritmo de contagem grava o número como decimal, por isso o código o converte em inteiro com `int()`, e `round()` arredonda a densidade a uma casa decimal. A comparação mostra porque convém dividir pela área. [Beja](https://pt.wikipedia.org/wiki/Distrito_de_Beja) tem tantos museus como [Faro](https://pt.wikipedia.org/wiki/Distrito_de_Faro), 29, mas, como é o maior distrito do continente, fica entre os de densidade mais baixa.

A última linha confere o total. Depois de uma operação espacial, compare sempre o número de pontos contados com o número de pontos de entrada: é a forma mais simples de detetar pontos que ficaram de fora. A Figura 17 mostra a lista completa e, na última linha da consola, o total.

{% include figure.html filename="introducao-pyqgis-17.png" alt="Captura de ecrã do QGIS com a consola mais alta do que nas figuras anteriores. No painel Camadas, a camada museus por 1.000 km², no fim da lista, está assinalada com o número 1. Na consola, a lista dos 18 distritos, de Lisboa 123 43.7 a Bragança 7 1.1, está assinalada com o número 2, e a linha Total contado: 512 de 512 com o número 3." caption="Figura 17: A camada com a densidade de museus (1), os distritos ordenados pela densidade (2) e a verificação do total (3)." %}

## Definir a Simbologia

A simbologia é o conjunto de regras que define como cada elemento é desenhado. No PyQGIS, essas regras ficam num *renderizador*, que se associa à camada. A [documentação do QGIS sobre as propriedades das camadas vetoriais](https://docs.qgis.org/latest/pt_PT/docs/user_manual/working_with_vector/vector_properties.html) descreve todos os tipos de renderizador.

O projeto tem agora várias camadas sobrepostas. Antes de mudar a simbologia, deixe visíveis só as duas que vão para o mapa final e aproxime o mapa de Portugal continental:

```python
arvore = QgsProject.instance().layerTreeRoot()
visiveis = (continente.id(), por_distrito.id())
for no in arvore.findLayers():
    no.setItemVisibilityChecked(no.layerId() in visiveis)

iface.setActiveLayer(por_distrito)
iface.zoomToActiveLayer()
```

`findLayers()` devolve as camadas da lista de camadas, e `setItemVisibilityChecked()` liga ou desliga cada uma, como as caixas de verificação do painel Camadas. As duas últimas linhas tornam ativa a camada dos distritos e ajustam o mapa à extensão dela. Só funcionam dentro do QGIS, porque usam o objeto `iface`.

### Cores por Tipo de Museu

Uma simbologia *categorizada* atribui um símbolo a cada valor de um campo. Crie um símbolo de ponto por tipo de museu e junte-os num renderizador:

```python
cores = {
    "geral": "#9e9e9e",
    "arte": "#e7298a",
    "religião": "#7570b3",
    "casa-museu": "#d95f02",
    "ciência e técnica": "#1b9e77",
    "arqueologia e história": "#a6761d",
    "etnografia": "#66a61e",
    "centro de interpretação": "#e6ab02",
}

categorias = []
for valor, cor in cores.items():
    simbolo = QgsMarkerSymbol.createSimple({
        "name": "circle",
        "color": cor,
        "size": "2",
        "outline_color": "white",
        "outline_width": "0.2",
    })
    categorias.append(QgsRendererCategory(valor, simbolo, valor))

renderizador = QgsCategorizedSymbolRenderer("tipo", categorias)
continente.setRenderer(renderizador)
continente.triggerRepaint()
```

`QgsMarkerSymbol.createSimple()` recebe um dicionário com as propriedades do símbolo: a forma, a cor de preenchimento, o tamanho em milímetros e o contorno. As cores estão escritas no [sistema hexadecimal](https://pt.wikipedia.org/wiki/Sistema_de_numera%C3%A7%C3%A3o_hexadecimal) usado nas [cores da web](https://en.wikipedia.org/wiki/Web_colors). O cinzento, menos visível, fica para a categoria `geral`, para destacar os museus com tema identificado. `triggerRepaint()` pede ao QGIS que volte a desenhar a camada. A Figura 18 mostra o resultado no mapa e no painel Camadas.

{% include figure.html filename="introducao-pyqgis-18.png" alt="Captura de ecrã do QGIS. No painel Camadas, só as camadas museus do continente e museus por 1.000 km² estão visíveis. A legenda da primeira, com uma cor diferente para cada um dos oito tipos de museu, está assinalada com o número 1. No mapa, assinalado com o número 2, Portugal continental aparece com os pontos coloridos por tipo." caption="Figura 18: A simbologia categorizada no painel Camadas (1) e no mapa (2)." %}

### Classes para a Densidade por Distrito

Para os distritos, use uma simbologia *graduada*, que divide os valores em intervalos e dá uma cor a cada um. O resultado é um [mapa coroplético](https://pt.wikipedia.org/wiki/Mapa_coropl%C3%A9tico). Os valores vão de 1,1 a 43,7 museus por 1.000 km², e só dois distritos passam de 10. Por isso, em vez de pedir ao QGIS que calcule as classes, defina-as à mão:

```python
classes = [
    (0, 2.5, "menos de 2,5", "#fee5d9"),
    (2.5, 5, "2,5 a 5", "#fcae91"),
    (5, 10, "5 a 10", "#fb6a4a"),
    (10, 25, "10 a 25", "#de2d26"),
    (25, 100, "mais de 25", "#a50f15"),
]

intervalos = []
for minimo, maximo, rotulo, cor in classes:
    simbolo = QgsFillSymbol.createSimple({
        "color": cor,
        "outline_color": "#7f7f7f",
        "outline_width": "0.2",
    })
    intervalos.append(QgsRendererRange(minimo, maximo, simbolo, rotulo))

renderizador = QgsGraduatedSymbolRenderer("por_1000_km2", intervalos)
por_distrito.setRenderer(renderizador)
por_distrito.triggerRepaint()
```

Um valor que coincida com o limite entre duas classes, como 5 ou 10, fica na primeira classe que o inclui. Definir as classes à mão é uma decisão interpretativa, e deve ser explicada a quem lê o mapa. Com classes de amplitude igual, por exemplo, quase todos os distritos ficariam na mesma cor, e as diferenças entre o interior e o litoral desapareceriam. A Figura 19 mostra o mapa coroplético com os museus por cima.

{% include figure.html filename="introducao-pyqgis-19.png" alt="Captura de ecrã do QGIS. No painel Camadas, a legenda da camada museus por 1.000 km², com cinco classes de cor, de menos de 2,5 a mais de 25, está assinalada com o número 1. No mapa, assinalado com o número 2, os distritos aparecem em tons de vermelho, mais escuros em Lisboa e no Porto e mais claros no interior, com os pontos dos museus por cima." caption="Figura 19: As cinco classes da simbologia graduada no painel Camadas (1) e o mapa coroplético resultante (2)." %}

## Exportar o Mapa

Para exportar um mapa com título e legenda, o QGIS usa uma [composição de impressão](https://docs.qgis.org/latest/pt_PT/docs/user_manual/print_composer/index.html), uma página onde se arrumam o mapa e os restantes elementos. Esta secção cria a composição, acrescenta-lhe os elementos e exporta o resultado.

### Criar a Composição

A classe `QgsPrintLayout` representa uma composição. Para poder executar o código várias vezes, comece por apagar uma composição antiga com o mesmo nome:

```python
projeto = QgsProject.instance()
gestor = projeto.layoutManager()
nome = "Museus por distrito"
antiga = gestor.layoutByName(nome)
if antiga:
    gestor.removeLayout(antiga)

composicao = QgsPrintLayout(projeto)
composicao.initializeDefaults()
composicao.setName(nome)
gestor.addLayout(composicao)

pagina = composicao.pageCollection().page(0)
pagina.setPageSize("A4", QgsLayoutItemPage.Orientation.Portrait)
```

`initializeDefaults()` cria uma página A4. A última linha põe-na na vertical, em orientação de retrato, mais adequada à forma de Portugal continental. Se nada for indicado, as medidas de uma composição estão em milímetros. A Figura 20 mostra a composição, ainda vazia, aberta no editor de composições do QGIS.

{% include figure.html filename="introducao-pyqgis-20.png" alt="Captura de ecrã do editor de composições do QGIS. No centro, uma página A4 em branco, na vertical, está assinalada com o número 1." caption="Figura 20: A composição Museus por distrito, com uma página A4 na vertical e ainda sem elementos (1)." %}

### Acrescentar Mapa, Título, Legenda e Nota

O mapa é um elemento da composição, representado pela classe `QgsLayoutItemMap`. Defina a posição e o tamanho, o sistema de coordenadas, as camadas a mostrar e a área visível:

```python
mapa = QgsLayoutItemMap(composicao)
composicao.addLayoutItem(mapa)
mapa.attemptMove(QgsLayoutPoint(10, 25))
mapa.attemptResize(QgsLayoutSize(190, 240))
mapa.setCrs(QgsCoordinateReferenceSystem("EPSG:3763"))
mapa.setLayers([continente, por_distrito])

extensao = por_distrito.extent()
extensao.grow(15000)
mapa.zoomToExtent(extensao)
```

`setLayers()` recebe as camadas pela ordem em que são desenhadas, de cima para baixo. A extensão, devolvida por `extent()`, é o [retângulo envolvente](https://en.wikipedia.org/wiki/Minimum_bounding_rectangle) que contém a camada. `grow(15000)` acrescenta-lhe uma margem de 15 km, indicada em metros porque o mapa está em PT-TM06. A Figura 21 mostra o mapa na página.

{% include figure.html filename="introducao-pyqgis-21.png" alt="Captura de ecrã do editor de composições do QGIS. Na página, o mapa de Portugal continental, com os distritos coloridos e os pontos dos museus, está assinalado com o número 1." caption="Figura 21: O mapa acrescentado à composição (1)." %}

Junte agora o título, a legenda e uma nota com a origem dos dados:

```python
titulo = QgsLayoutItemLabel(composicao)
titulo.setText("Museus no Wikidata por distrito")
formato = QgsTextFormat()
formato.setSize(18)
titulo.setTextFormat(formato)
composicao.addLayoutItem(titulo)
titulo.attemptMove(QgsLayoutPoint(10, 10))
titulo.attemptResize(QgsLayoutSize(190, 12))

legenda = QgsLayoutItemLegend(composicao)
legenda.setLinkedMap(mapa)
legenda.setAutoUpdateModel(False)
raiz = legenda.model().rootGroup()
raiz.clear()
raiz.addLayer(continente)
raiz.addLayer(por_distrito)
composicao.addLayoutItem(legenda)
legenda.attemptMove(QgsLayoutPoint(140, 150))

nota = QgsLayoutItemLabel(composicao)
nota.setText("Dados: Wikidata (CC0) e CAOP 2025 (DGT).")
composicao.addLayoutItem(nota)
nota.attemptMove(QgsLayoutPoint(10, 270))
nota.attemptResize(QgsLayoutSize(190, 8))
```

Se nada for indicado, uma legenda mostra todas as camadas do projeto. As linhas com `setAutoUpdateModel(False)` e `raiz.clear()` deixam na legenda só as duas camadas do mapa. O título da legenda de cada camada é o nome da camada, por isso a camada dos distritos se chama "museus por 1.000 km²". A Figura 22 mostra a composição completa.

{% include figure.html filename="introducao-pyqgis-22.png" alt="Captura de ecrã do editor de composições do QGIS com a composição completa. No topo, o título Museus no Wikidata por distrito está assinalado com o número 1. À direita do mapa, a legenda com os tipos de museu e as classes de densidade está assinalada com o número 2. Em baixo, a nota sobre a origem dos dados está assinalada com o número 3." caption="Figura 22: A composição com o título (1), a legenda (2) e a nota sobre a origem dos dados (3)." %}

### Exportar para PNG e PDF

O exportador grava a composição em dois formatos: PNG, uma imagem, e PDF, um documento pronto a imprimir.

```python
exportador = QgsLayoutExporter(composicao)

definicoes = QgsLayoutExporter.ImageExportSettings()
definicoes.dpi = 150
definicoes.generateWorldFile = False
definicoes.exportMetadata = False
estado = exportador.exportToImage(
    str(pasta / "mapa_museus.png"), definicoes
)
print(estado == QgsLayoutExporter.ExportResult.Success)

estado = exportador.exportToPdf(
    str(pasta / "mapa_museus.pdf"),
    QgsLayoutExporter.PdfExportSettings(),
)
print(estado == QgsLayoutExporter.ExportResult.Success)
```

```
True
True
```

Encontra os dois ficheiros na sua pasta de dados. A composição fica também guardada no projeto e pode abri-la no gestor de composições do QGIS para a ajustar à mão. A Figura 23 mostra a confirmação na consola, e a Figura 24 mostra o mapa exportado.

{% include figure.html filename="introducao-pyqgis-23.png" alt="Captura de ecrã do QGIS. Na consola, os dois valores True devolvidos pela exportação para PNG e para PDF estão assinalados com os números 1 e 2." caption="Figura 23: A confirmação das exportações para PNG (1) e para PDF (2)." %}

{% include figure.html filename="introducao-pyqgis-24.png" alt="Mapa de Portugal continental com o título Museus no Wikidata por distrito. Os 18 distritos estão coloridos em cinco tons de vermelho, conforme o número de museus por 1.000 km². Lisboa tem o tom mais escuro, seguida do Porto e de Braga. Os distritos de Bragança, Vila Real e Évora têm o tom mais claro. Os museus aparecem como pequenos pontos coloridos por tipo. A legenda está à direita e, em baixo, uma nota indica que os dados vêm do Wikidata e da CAOP 2025." caption="Figura 24: O mapa exportado para PNG." %}

## Reunir Tudo num Script

Até aqui, executou o código bloco a bloco. O ficheiro [`mapa_museus.py`](/assets/introducao-pyqgis/mapa_museus.py) junta os passos essenciais num único script, sem as instruções de exploração. Abra-o no editor de Python do QGIS e execute-o. O script faz o seguinte:

1. Lê o CSV e o GeoPackage
2. Reprojeta os pontos para um GeoPackage editável
3. Corrige o ano do Museu Nacional dos Coches
4. Junta a cada museu o concelho e o distrito onde está
5. Guarda só os museus do continente
6. Dissolve os concelhos em distritos, conta os museus e calcula a densidade
7. Define a simbologia e acrescenta as camadas ao projeto
8. Cria a composição e exporta o mapa em PNG e PDF

Ao contrário dos blocos anteriores, o script importa explicitamente todas as classes que usa. Isso torna-o legível fora da consola e permite executá-lo sem abrir a interface, como se explica no Apêndice 2.

Experimente alterar uma decisão e executar o script de novo. Por exemplo, mude o campo do renderizador graduado para `n_museus` e compare o mapa dos números absolutos com o mapa da densidade, ou guarde só os museus de um tipo antes de contar. O mapa refaz-se em segundos, e o script continua a documentar o que foi feito.

## O Que o Mapa Mostra

O mapa da Figura 24 mostra uma concentração de museus no litoral, sobretudo nos distritos de Lisboa e do Porto, e densidades baixas no interior. Antes de tirar conclusões sobre a rede de museus do país, porém, convém lembrar de onde vêm os dados. Nem todos os museus portugueses estão no Wikidata, e a cobertura depende do trabalho de quem o edita, que não é igual em todas as regiões nem em todos os tipos de museu.

Há ainda limitações próprias deste registo. Alguns elementos descrevem o edifício e não a instituição, como uma igreja ou um convento que acolhe um museu, e nesses casos o ano pode ser o da construção. As categorias de tipo resultam de regras simples, e quase metade dos museus ficou na categoria `geral`. Sem a entidade gestora, não é possível separar os museus do Estado dos museus municipais ou privados. Para isso, seria preciso juntar a esta camada outra lista, por exemplo a dos museus de uma rede ou de uma tutela, através do identificador do Wikidata e do algoritmo `native:joinattributestable`.

A escolha do indicador também conta. A densidade por área favorece os distritos pequenos e urbanos, e uma densidade por habitante daria outra ordenação. Os investigadores britânicos Ian N. Gregory e Paul S. Ell discutem, em *Historical GIS: Technologies, Methodologies and Scholarship*, a forma como a qualidade e a incerteza das fontes condicionam um SIG histórico.[^4] Os ensaios reunidos pelos investigadores norte-americanos David J. Bodenhamer, John Corrigan e Trevor M. Harris em *The Spatial Humanities: GIS and the Future of Humanities Scholarship* defendem, no mesmo sentido, um uso crítico destas ferramentas nas humanidades.[^5]

Um script não corrige as lacunas da fonte, mas torna visíveis as decisões tomadas: quantos registos foram excluídos, porquê, e como os resultados mudam quando se muda o critério. Ao usar este método com os seus próprios dados, mantenha a mesma pergunta: o que está a ser contado e o que fica de fora?

## Aplicar o Método Noutras Línguas e Lugares

O método não depende da língua dos dados. O PyQGIS trabalha com texto em UTF-8, e os mesmos passos servem para fontes em qualquer língua ou sistema de escrita.

A interface do QGIS está traduzida em muitas línguas, incluindo o português de Portugal e do Brasil, mas os nomes das classes da API e os identificadores dos algoritmos do Processing estão sempre em inglês. A [documentação do QGIS](https://docs.qgis.org/latest/pt_PT/docs/user_manual/processing/index.html) também existe em várias línguas, o que ajuda leitores e tradutores.

A consulta do Apêndice 1 adapta-se mudando o país. Os identificadores do Wikidata para o Brasil, Angola e Moçambique, por exemplo, são Q155, Q916 e Q1029. Os limites administrativos devem vir da agência cartográfica de cada país, como o [Instituto Brasileiro de Geografia e Estatística](https://pt.wikipedia.org/wiki/Instituto_Brasileiro_de_Geografia_e_Estat%C3%ADstica) (IBGE), no caso do Brasil. Nesse caso, os municípios agrupar-se-iam em estados, e não em distritos, mas os passos seriam os mesmos. Os nomes no Wikidata existem em muitas línguas e escolhem-se na própria consulta.

## Conclusão e Próximos Passos

Nesta lição, aprendeu a usar o PyQGIS para carregar camadas, ler e filtrar elementos, editar atributos, chamar algoritmos da caixa Processing, juntar atributos pela localização, dissolver polígonos, calcular um indicador, definir a simbologia e exportar um mapa. Viu também como um script reúne estes passos e documenta as decisões que estão por trás de um mapa.

Para continuar, consulte estes recursos:

* O [PyQGIS Developer Cookbook](https://docs.qgis.org/latest/pt_PT/docs/pyqgis_developer_cookbook/index.html), o guia oficial, que cobre temas que esta lição não aborda, como a criação de [complementos](https://pt.wikipedia.org/wiki/Plug-in)
* A [referência da API PyQGIS](https://qgis.org/pyqgis/), que descreve todas as classes e métodos de cada versão
* As lições [Geocodificando Dados Históricos com o QGIS](/pt/licoes/geocodificando-qgis) e [Georreferenciamento com o QGIS 3.20](/pt/licoes/georreferenciamento-qgis), que ensinam operações que pode agora repetir por código

## Apêndice 1: Como os Dados Foram Preparados

Os dados de `museus.csv` foram obtidos em 2026-12-20 no [serviço de consultas do Wikidata](https://query.wikidata.org/), com uma consulta em [SPARQL](https://pt.wikipedia.org/wiki/SPARQL), a linguagem de consulta usada pelo Wikidata. A consulta procura os elementos que são [museus](https://www.wikidata.org/wiki/Q33506), ou de um tipo de museu, com [país](https://www.wikidata.org/wiki/Property:P17) Portugal e [coordenadas](https://www.wikidata.org/wiki/Property:P625). Exclui os museus com data de dissolução ou de encerramento. O texto completo está no ficheiro [`consulta_wikidata.rq`](/assets/introducao-pyqgis/consulta_wikidata.rq).

O resultado foi preparado com o script [`preparar_dados.py`](/assets/introducao-pyqgis/preparar_dados.py), segundo estas regras:

1. Ficou um registo por museu; quando o Wikidata indica várias coordenadas ou vários lugares, ficou o primeiro por ordem alfabética
2. O ano é o mais antigo entre a [data de fundação](https://www.wikidata.org/wiki/Property:P571) e a [data de abertura oficial](https://www.wikidata.org/wiki/Property:P1619), e os anos anteriores a 1500 ou posteriores a 2026 foram tratados como erros
3. O tipo resulta dos tipos do Wikidata e, quando estes são genéricos, de palavras do nome, como "casa-museu", "arte" ou "igreja"
4. Os museus sem tipo identificado ficaram na categoria `geral`

A camada `concelhos.gpkg` foi extraída da CAOP de 2025. As geometrias foram simplificadas com o programa [mapshaper](https://mapshaper.org/), que mantém as fronteiras comuns entre concelhos vizinhos, para que a dissolução em distritos não deixe falhas. O ficheiro [`LEIA-ME.md`](/assets/introducao-pyqgis/LEIA-ME.md), junto dos dados, descreve cada passo.

## Apêndice 2: Executar o Script Fora da Interface

O mesmo script pode correr sem abrir a janela do QGIS, por exemplo para gerar mapas em série. Para isso, o Python tem de saber onde está a instalação do QGIS, e esse caminho muda de um sistema operativo para outro. Descubra-o na consola do QGIS:

```python
print(QgsApplication.prefixPath())
print(QgsApplication.pkgDataPath())
```

A Figura 25 mostra o resultado numa instalação em Linux.

{% include figure.html filename="introducao-pyqgis-25.png" alt="Captura de ecrã do QGIS. Na consola, os dois comandos devolvem os caminhos /usr, assinalado com o número 1, e /usr/share/qgis, assinalado com o número 2." caption="Figura 25: Os dois caminhos de uma instalação do QGIS em Linux (1 e 2)." %}

Escreva os dois caminhos no ficheiro [`executar_fora_do_qgis.py`](/assets/introducao-pyqgis/executar_fora_do_qgis.py), que inicializa o QGIS, carrega a caixa Processing e executa `mapa_museus.py`:

```python
"""Executa mapa_museus.py sem abrir a interface do QGIS.

Antes de usar, confirme na consola do QGIS os dois caminhos:
    QgsApplication.prefixPath()
    QgsApplication.pkgDataPath()
e substitua-os abaixo.
"""
import sys
from pathlib import Path

from qgis.core import QgsApplication

PREFIXO = "/usr"
DADOS_QGIS = "/usr/share/qgis"

QgsApplication.setPrefixPath(PREFIXO, True)
aplicacao = QgsApplication([], False)
aplicacao.initQgis()

sys.path.append(str(Path(DADOS_QGIS) / "python" / "plugins"))
from processing.core.Processing import Processing  # noqa: E402

Processing.initialize()

script = Path(__file__).with_name("mapa_museus.py")
exec(script.read_text(encoding="utf-8"))

aplicacao.exitQgis()
```

Execute-o com o Python do QGIS, não com outro Python que tenha instalado. No Windows, use o ambiente de linha de comandos [OSGeo4W](https://trac.osgeo.org/osgeo4w/), instalado com o QGIS. No Linux, o Python do sistema costuma servir. No macOS, use o Python que vem dentro da aplicação do QGIS. O [PyQGIS Developer Cookbook](https://docs.qgis.org/latest/pt_PT/docs/pyqgis_developer_cookbook/index.html) explica a configuração de cada sistema em pormenor.

## Notas de Fim

[^1]: Projeto QGIS, "Roadmap", consultado em 2026-12-20, https://qgis.org/resources/roadmap/.

[^2]: QGIS Development Team, *QGIS Geographic Information System*, versão 4.2 (2026), GPL, https://github.com/qgis/QGIS.

[^3]: Turismo de Portugal, "Museu Nacional dos Coches", Visit Portugal, consultado em 2026-12-20, https://www.visitportugal.com/pt-pt/content/museu-nacional-dos-coches.

[^4]: Ian N. Gregory e Paul S. Ell, *Historical GIS: Technologies, Methodologies and Scholarship*, Cambridge Studies in Historical Geography 39 (Cambridge: Cambridge University Press, 2007).

[^5]: David J. Bodenhamer, John Corrigan e Trevor M. Harris, eds., *The Spatial Humanities: GIS and the Future of Humanities Scholarship* (Bloomington: Indiana University Press, 2010).
