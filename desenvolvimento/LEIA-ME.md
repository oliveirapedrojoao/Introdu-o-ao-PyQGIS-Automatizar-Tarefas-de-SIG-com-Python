# Materiais de Desenvolvimento

Esta pasta guarda o que foi usado para escrever, testar e ilustrar a lição. Não faz parte da submissão ao *Programming Historian*.

| Pasta ou ficheiro | Conteúdo |
| --- | --- |
| `licao_modelo.md` | Texto da lição com marcadores: `{{b01}}` a `{{b25}}` para os blocos de código e `{{FIG:01}}` a `{{FIG:13}}` para as figuras |
| `codigo/` | Os 25 blocos de código da lição (`b01.py` a `b25.py`) e o bloco do Apêndice 2 (`apendice.py`), pela ordem em que aparecem |
| `dados-brutos/` | Resultado da consulta ao Wikidata (2026-12-20), antes de `preparar_dados.py` |
| `consultas-exploratorias/` | Consultas SPARQL usadas para avaliar a cobertura do Wikidata (tipos de museu, entidades gestoras, datas, redes de museus) |
| `scripts/montar_licao.py` | Junta o modelo, os blocos e as legendas das figuras e escreve `licao/introducao-pyqgis.md` |
| `scripts/gerar_versao_github.py` | Escreve `pre-visualizacao/introducao-pyqgis.md`, com as figuras em Markdown normal |
| `scripts/gerar_previsualizacao.py` | Escreve a pré-visualização HTML com as imagens incluídas |
| `scripts/testar_blocos.py` | Executa os blocos de `codigo/` pela ordem, fora da interface do QGIS |
| `figuras/` | Scripts que abrem o QGIS, executam os blocos, gravam as capturas e desenham as anotações |

## Refazer a Lição Depois de Mudar o Texto ou o Código

A partir da pasta `desenvolvimento/`:

```
python3 scripts/montar_licao.py
python3 scripts/gerar_versao_github.py
python3 scripts/gerar_previsualizacao.py ../pre-visualizacao/introducao-pyqgis.html
```

O terceiro comando precisa dos pacotes `markdown` e `pygments`. As legendas e os textos alternativos das figuras estão no dicionário `FIGURAS` de `montar_licao.py`.

## Testar os Blocos

Com os dados numa pasta `pyqgis-museus` dentro da pasta pessoal, use o Python do QGIS:

```
python3 scripts/testar_blocos.py codigo
```

O script foi escrito para Linux, com o QGIS instalado em `/usr`. Noutros sistemas, ajuste o caminho dos complementos do Processing no início do ficheiro.

## Refazer as Figuras

Os scripts de `figuras/` foram usados em Linux, com o QGIS 3.34 em português de Portugal e um ecrã virtual (Xvfb). Execute-os a partir da pasta `figuras/`:

```
Xvfb :95 -screen 0 1400x1100x24 &
DISPLAY=:95 QT_ENABLE_HIGHDPI_SCALING=0 QT_SCALE_FACTOR=1 \
  qgis --nologo --noversioncheck --lang pt_PT --code sessao_museus.py
DISPLAY=:95 LARG=1150 ALT=780 FONTE=12 ALTCONSOLA=380 LARGCAMADAS=240 \
  RAZAO=0.5 FICHEIRO=$HOME/pyqgis-museus/primeiros_comandos.py \
  qgis --nologo --noversioncheck --lang pt_PT --code captura.py
python3 anotar_museus.py
```

`sessao_museus.py` executa a lição inteira na consola e grava, na pasta `museus/`, uma captura e as posições dos elementos em cada passo; a lição usa só uma parte dessas capturas. `captura.py` grava a Figura 1, com a consola e o editor abertos; o ficheiro `primeiros_comandos.py` mostrado no editor contém o bloco `b02.py`. `anotar_museus.py` reduz as capturas a 840 px, desenha as caixas e os números e escreve as figuras na pasta `saida_museus/`. A Figura 13 é o `mapa_museus.png` exportado pelo bloco `b25.py`.
