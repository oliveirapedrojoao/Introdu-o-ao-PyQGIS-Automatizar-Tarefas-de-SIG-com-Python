# Introdução ao PyQGIS: Automatizar Tarefas de SIG com Python

Proposta de lição original para o [*Programming Historian* em português](https://programminghistorian.org/pt/). A lição ensina a usar o PyQGIS, a interface de programação em Python do QGIS, para carregar, filtrar, editar e analisar dados geográficos e exportar um mapa a partir de um script reprodutível.

O exemplo usa a localização de 554 museus de Portugal registados no Wikidata e os limites dos concelhos de Portugal continental (CAOP 2025). Ao longo da lição, cada museu recebe o concelho e o distrito onde está, os concelhos são agregados em 18 distritos e calcula-se o número de museus por 1.000 km².

**Estado:** proposta em preparação, ainda não submetida. O código foi testado no QGIS 3.34; a lição destina-se ao QGIS 4.4 LTR.

**Autor:** João Pedro Oliveira

## Ler a Lição

- [`pre-visualizacao/introducao-pyqgis.md`](pre-visualizacao/introducao-pyqgis.md): versão que o GitHub mostra com as 13 figuras
- [`pre-visualizacao/introducao-pyqgis.html`](pre-visualizacao/introducao-pyqgis.html): página autónoma, com as imagens incluídas, para descarregar e abrir no navegador
- [`licao/introducao-pyqgis.md`](licao/introducao-pyqgis.md): o ficheiro a submeter, no modelo Markdown do *Programming Historian*. As figuras usam a etiqueta `{% include figure.html %}`, que só funciona no site do PH, por isso não aparecem quando o ficheiro é aberto no GitHub

## Estrutura do Repositório

```
introducao-pyqgis/
├── README.md
├── LICENSE.md
├── licao/
│   └── introducao-pyqgis.md          lição no modelo do PH (a submeter)
├── images/
│   └── introducao-pyqgis/            13 figuras (PNG, 840 px no lado maior)
├── assets/
│   └── introducao-pyqgis/            dados e scripts que acompanham a lição
│       ├── museus.csv
│       ├── concelhos.gpkg
│       ├── mapa_museus.py
│       ├── executar_fora_do_qgis.py
│       ├── preparar_dados.py
│       ├── consulta_wikidata.rq
│       └── LEIA-ME.md
├── proposta/
│   └── formulario-proposta-introducao-pyqgis.txt
├── pre-visualizacao/
│   ├── introducao-pyqgis.md          versão legível no GitHub
│   └── introducao-pyqgis.html        versão autónoma
└── desenvolvimento/                  materiais de trabalho (ver LEIA-ME.md)
    ├── licao_modelo.md
    ├── codigo/                       os 25 blocos da lição, testados um a um
    ├── dados-brutos/
    ├── consultas-exploratorias/
    ├── scripts/
    └── figuras/
```

As pastas `images/introducao-pyqgis/` e `assets/introducao-pyqgis/` seguem a organização do repositório do *Programming Historian*, para que os ficheiros possam passar para lá sem mudar de nome.

## Dados

| Ficheiro | Conteúdo | Origem e licença |
| --- | --- | --- |
| `museus.csv` | 554 museus com nome, tipo, ano, lugar e coordenadas | Wikidata, consulta de 2026-12-20, domínio público (CC0) |
| `concelhos.gpkg` | 278 concelhos de Portugal continental, com o distrito, em EPSG:3763 | Carta Administrativa Oficial de Portugal 2025, Direção-Geral do Território; licença a confirmar |

O ficheiro [`assets/introducao-pyqgis/LEIA-ME.md`](assets/introducao-pyqgis/LEIA-ME.md) descreve os campos, a preparação e as limitações dos dados.

## Reproduzir o Mapa

1. Instale o QGIS (versão 3.34 ou mais recente; a lição destina-se à 4.4 LTR)
2. Copie o conteúdo de `assets/introducao-pyqgis/` para uma pasta chamada `pyqgis-museus`, dentro da sua pasta pessoal
3. Abra `mapa_museus.py` no editor de Python do QGIS e execute-o

O script cria `mapa_museus.png` e `mapa_museus.pdf` na mesma pasta. Para o executar sem abrir a interface do QGIS, siga o Apêndice 2 da lição.

## Submissão ao *Programming Historian*

Segundo as [diretrizes para autores](https://programminghistorian.org/pt/directrizes-autor):

1. Enviar o formulário em `proposta/` para portugues@programminghistorian.org
2. Se a proposta for aceite, entregar a lição em `licao/`, as figuras de `images/introducao-pyqgis/` e os dados de `assets/introducao-pyqgis/`, cada conjunto à parte

Antes do envio, falta:

- [ ] Preencher o e-mail, o parágrafo pessoal da pergunta 5 e as ligações das perguntas 11 e 12 do formulário
- [ ] Confirmar com a DGT a licença da CAOP e a autorização para redistribuir o extrato
- [ ] Testar o código no QGIS 4.4 LTR, em Windows, macOS e Linux, e refazer as capturas nessa versão

## Licença

O texto, as figuras e o código estão sob a licença [Creative Commons Atribuição 4.0 Internacional](https://creativecommons.org/licenses/by/4.0/deed.pt) (CC BY 4.0). Os dados têm licenças próprias, indicadas em [`LICENSE.md`](LICENSE.md).
