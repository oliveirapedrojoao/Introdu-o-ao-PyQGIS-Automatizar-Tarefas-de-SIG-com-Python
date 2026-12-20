# Dados da lição «Introdução ao PyQGIS»

## Ficheiros

| Ficheiro | Conteúdo |
| --- | --- |
| `museus.csv` | 554 museus de Portugal com coordenadas, segundo o Wikidata (512 no continente, 42 nos Açores e na Madeira) |
| `concelhos.gpkg` | Limites dos 278 concelhos de Portugal continental, com o distrito de cada um (camada `concelhos`), CAOP 2025, em ETRS89 / PT-TM06 (EPSG:3763) |
| `mapa_museus.py` | Script completo da lição |
| `executar_fora_do_qgis.py` | Exemplo para executar o script sem abrir a interface do QGIS |
| `consulta_wikidata.rq` | Consulta SPARQL usada para obter os dados brutos |
| `preparar_dados.py` | Script que transforma o resultado da consulta em `museus.csv` |

## Campos de `museus.csv`

| Campo | Descrição |
| --- | --- |
| `wikidata_id` | Identificador do museu no Wikidata (ex.: Q1659559, Museu Nacional dos Coches) |
| `nome` | Nome no Wikidata (rótulo em português ou, na falta dele, noutra língua) |
| `tipo` | `geral`, `arte`, `religião`, `casa-museu`, `ciência e técnica`, `arqueologia e história`, `etnografia` ou `centro de interpretação` |
| `ano` | Ano mais antigo entre a data de fundação (P571) e a data de abertura oficial (P1619). Vazio quando não existe |
| `lugar` | Unidade administrativa onde o museu se situa (P131), que pode ser um concelho ou uma freguesia |
| `longitude`, `latitude` | Coordenadas do museu (P625), em graus decimais, WGS 84 (EPSG:4326) |

Contagem por tipo: geral 258, arte 63, religião 50, casa-museu 45, ciência e técnica 43, arqueologia e história 35, etnografia 32, centro de interpretação 28. Há 292 museus sem ano.

## Origem e preparação

- **Wikidata.** Consulta feita a 20 de dezembro de 2026 no serviço https://query.wikidata.org/ (ficheiro `consulta_wikidata.rq`). A consulta procura elementos que são museus ou um tipo de museu (P31/P279* Q33506), com país Portugal (P17 Q45) e coordenadas (P625), e exclui os que têm data de dissolução (P576), data de encerramento (P3999) ou o tipo «museu desaparecido» (Q123124127). Os dados do Wikidata estão em domínio público (CC0).
- **Preparação** (`preparar_dados.py`, executado com `python preparar_dados.py resultado.csv museus.csv`):
  1. Ficou um registo por museu. Quando o Wikidata indica várias coordenadas ou vários lugares, ficou o primeiro por ordem alfabética.
  2. O ano é o mais antigo entre a data de fundação e a data de abertura oficial. Anos anteriores a 1500 ou posteriores a 2026 foram tratados como erros e deixados vazios.
  3. O tipo resulta primeiro dos tipos do Wikidata (P31) e, quando estes são genéricos, de palavras do nome (por exemplo, «casa-museu», «arte», «igreja», «arqueologia»), pela ordem da lista `TIPOS` do script. Os museus sem tipo identificado ficaram na categoria `geral`.
  4. Os registos estão ordenados pelo nome.
- **CAOP 2025.** Carta Administrativa Oficial de Portugal, versão 2025, publicada pela Direção-Geral do Território (DGT) em https://www.dgterritorio.gov.pt/. Extraiu-se a camada `cont_municipios` do ficheiro `Continente_CAOP2025.gpkg`, mantendo os campos `dtmn`, `concelho` (originalmente `municipio`), `distrito` (originalmente `distrito_ilha`) e `area_ha`. As geometrias foram simplificadas com o programa mapshaper (https://mapshaper.org/), que mantém as fronteiras comuns entre concelhos vizinhos, para que a dissolução em distritos não deixe falhas:

```
ogr2ogr -f GeoJSON mun.geojson Continente_CAOP2025.gpkg \
  -sql "SELECT dtmn, municipio AS concelho, distrito_ilha AS distrito, \
        area_ha, geom FROM cont_municipios ORDER BY dtmn"
mapshaper mun.geojson -simplify 3% keep-shapes -clean \
  -o mun_s.geojson precision=1
ogr2ogr -f GPKG concelhos.gpkg mun_s.geojson -nln concelhos \
  -nlt MULTIPOLYGON -a_srs EPSG:3763 -makevalid
```

  O campo `area_ha` é a área oficial da CAOP e não a área do polígono simplificado.

  [Confirmar com a DGT a licença da CAOP e a autorização para redistribuir este extrato nos servidores do *Programming Historian*.]

## Limitações conhecidas

- O Wikidata não é um inventário completo dos museus portugueses. A cobertura depende de quem o edita e não é igual em todas as regiões nem em todos os tipos de museu.
- Alguns elementos descrevem o edifício e não a instituição (uma igreja, um convento ou um palácio que acolhe um museu). Nesses casos, o ano pode ser o da construção.
- Quase metade dos museus ficou na categoria `geral`, porque o Wikidata regista a maioria apenas como «museu».
- O Wikidata só indica a entidade gestora (P137) de uma pequena parte dos museus, por isso estes dados não permitem distinguir os museus do Estado dos museus municipais ou privados. Para isso, é preciso juntar outra lista pelo identificador `wikidata_id`.
- O nome «Museu Nacional» não indica, por si só, quem gere o museu.
- Os 42 museus dos Açores e da Madeira não caem em nenhum polígono de `concelhos.gpkg`, que só cobre o continente.
