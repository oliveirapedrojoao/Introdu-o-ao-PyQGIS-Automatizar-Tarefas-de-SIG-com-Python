"""Reduz as capturas da lição dos museus a 840 px e desenha caixas e números."""
import json
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter

COR = (0x1a / 255, 0x56 / 255, 0xdb / 255)
ALT_LINHA = 22
PASTA = "museus"
SAIDA = "saida_museus"


def linhas(d, primeiro, ultimo=None, ordem=0):
    """Caixa à volta das linhas da consola entre a que começa por `primeiro`
    e a que começa por `ultimo` (ou só a primeira)."""
    cand = [l for l in d["linhas"] if l["texto"].startswith(primeiro)]
    assert len(cand) > ordem, (primeiro, [l["texto"] for l in d["linhas"]])
    a = cand[ordem]
    b = a
    if ultimo:
        cand2 = [l for l in d["linhas"] if l["texto"].startswith(ultimo) and l["n"] >= a["n"]]
        assert cand2, (ultimo, [l["texto"] for l in d["linhas"]])
        b = cand2[0]
    sel = [l for l in d["linhas"] if a["n"] <= l["n"] <= b["n"]]
    x1 = max(l["xfim"] for l in sel) + 7
    return (a["x"] - 5, a["y"] - 0.5, x1, b["y"] + ALT_LINHA + 0.5)


def camada(d, nome, filhos=False):
    c = d["camadas"][nome]
    x, y, w, h = c["linha"]
    y1 = y + h
    if filhos and c["filhos"]:
        fx, fy, fw, fh = c["filhos"][-1]
        y1 = fy + fh
    return (x - 4, y - 2, min(x + w - 2, 236), y1 + 2)


def barra_src(d):
    x, y, w, h, _ = d["src_projeto"]
    return (x - 3, y + 1, x + w + 2, y + h - 1)


def mapa_bbox(d, nome, margem=8, so_continente=False, so_pontos=False):
    """Caixa à volta do que está desenhado no mapa (pixéis não brancos)."""
    im = np.asarray(Image.open(f"{PASTA}/{nome}.png").convert("RGB")).astype(int)
    x, y, w, h = d["canvas"]
    sub = im[y + 3:y + h - 3, x + 3:x + w - 3]
    mask = (np.abs(sub - 255).sum(axis=2) > 40)
    if so_pontos:
        mask = (sub[:, :, 0] > 150) & (sub[:, :, 1] < 120) & (sub[:, :, 2] < 110)
    if so_continente:
        lx = d["pontos"]["lisboa"][0]
        cx = d["pontos"]["coimbra"][0]
        por_grau = (cx - lx) / 0.71
        corte = int(lx - 0.45 * por_grau) - (x + 3)
        mask[:, :max(corte, 0)] = False
    ys, xs = np.nonzero(mask)
    return (x + 3 + xs.min() - margem, y + 3 + ys.min() - margem,
            x + 3 + xs.max() + margem, y + 3 + ys.max() + margem)


def item_designer(d, chave, margem=4):
    x, y, w, h = d["itens"][chave] if chave != "pagina" else d["pagina"]
    return (x - margem, y - margem, x + w + margem, y + h + margem)


def toolbox_item(d, texto):
    for t, (x, y, w, h) in d["toolbox"]["itens"]:
        if t.startswith(texto):
            return (x - 22, y - 1, min(x + w, 236), y + h + 1)
    raise KeyError(texto)


def celula(d, chave):
    x, y, w, h = d["tabela"][chave]
    return (x - 2, y - 2, x + w + 2, y + h + 2)


def zona(d, chave, m=3):
    x, y, w, h = d[chave]
    return (x + m, y + m, x + w - m, y + h - m)


def desenhar(png, d, anotacoes, destino):
    orig = Image.open(png).convert("RGB")
    L = 840
    f = L / orig.width
    A = round(orig.height * f)
    img = orig.resize((L, A), Image.LANCZOS).filter(
        ImageFilter.UnsharpMask(radius=0.6, percent=40, threshold=2))
    img.save("/tmp/_base_m.png")
    sup = cairo.ImageSurface.create_from_png("/tmp/_base_m.png")
    ctx = cairo.Context(sup)

    def caixa(x0, y0, x1, y1, r=5):
        x0, y0, x1, y1 = [v * f for v in (x0, y0, x1, y1)]
        ctx.new_path(); ctx.new_sub_path()
        ctx.arc(x1 - r, y0 + r, r, -1.5708, 0)
        ctx.arc(x1 - r, y1 - r, r, 0, 1.5708)
        ctx.arc(x0 + r, y1 - r, r, 1.5708, 3.1416)
        ctx.arc(x0 + r, y0 + r, r, 3.1416, 4.7124)
        ctx.close_path()
        ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(4.5); ctx.stroke_preserve()
        ctx.set_source_rgb(*COR); ctx.set_line_width(2.2); ctx.stroke()

    def marca(cx, cy, n, raio=10.5):
        cx = min(max(cx, raio + 3), L - raio - 3)
        cy = min(max(cy, raio + 3), A - raio - 3)
        ctx.new_path()
        ctx.arc(cx, cy, raio + 2, 0, 6.2832); ctx.set_source_rgb(1, 1, 1); ctx.fill()
        ctx.arc(cx, cy, raio, 0, 6.2832); ctx.set_source_rgb(*COR); ctx.fill()
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(13.5)
        xb, yb, w, h, _, _ = ctx.text_extents(str(n))
        ctx.move_to(cx - xb - w / 2, cy - yb - h / 2)
        ctx.set_source_rgb(1, 1, 1); ctx.show_text(str(n))

    for a in anotacoes:
        x0, y0, x1, y1 = a["caixa"](d)
        caixa(x0, y0, x1, y1)
        lado = a.get("lado", "direita")
        if lado == "direita" and x1 * f + 28 > L:
            lado = "canto"
        if lado == "direita":
            marca(x1 * f + 15, (y0 + y1) / 2 * f, a["n"])
        elif lado == "esquerda":
            marca(x0 * f - 15, (y0 + y1) / 2 * f, a["n"])
        elif lado == "canto":
            marca(x1 * f - 4, y0 * f + 4, a["n"])
        elif lado == "baixo":
            marca((x0 + x1) / 2 * f, y1 * f + 14, a["n"])
        elif lado == "baixo_dir":
            marca(x1 * f - 16, y1 * f + 14, a["n"])
        elif lado == "canto_esq":
            marca(x0 * f + 4, y0 * f + 4, a["n"])
    sup.write_to_png(destino)
    return L, A


FIGURAS = [
 ("a_primeiros", [
    {"n": 1, "caixa": lambda d: linhas(d, "3.34", "EPSG:4326")},
    {"n": 2, "caixa": barra_src, "lado": "esquerda"}]),
 ("b_pasta", [
    {"n": 1, "caixa": lambda d: linhas(d, "/home/", "True")}]),
 ("c_csv", [
    {"n": 1, "caixa": lambda d: camada(d, "museus (CSV)"), "lado": "baixo_dir"},
    {"n": 2, "caixa": lambda d: mapa_bbox(d, "c_csv", so_pontos=True), "lado": "esquerda"},
    {"n": 3, "caixa": lambda d: linhas(d, "True")}]),
 ("d_gpkg", [
    {"n": 1, "caixa": lambda d: camada(d, "concelhos")},
    {"n": 2, "caixa": lambda d: mapa_bbox(d, "d_gpkg", so_continente=True),
     "lado": "esquerda"}]),
 ("e_src", [
    {"n": 1, "caixa": lambda d: linhas(d, "museus (CSV) 554", "concelhos 278")},
    {"n": 2, "caixa": lambda d: linhas(d, "wikidata_id text", "latitude double")},
    {"n": 3, "caixa": barra_src, "lado": "esquerda"}]),
 ("f_percorrer", [
    {"n": 1, "caixa": lambda d: linhas(d, "Adega em Alcobaça", "    -8.62162")}]),
 ("g_contar", [
    {"n": 1, "caixa": lambda d: linhas(d, "geral 258", "centro de interpretação 28")}]),
 ("h_expressao", [
    {"n": 1, "caixa": lambda d: linhas(d, "Museu Nacional da Imprensa",
                                       "Museu Nacional Grão Vasco")}]),
 ("i_subset", [
    {"n": 1, "caixa": lambda d: camada(d, "museus (CSV)"), "lado": "baixo_dir"},
    {"n": 2, "caixa": lambda d: mapa_bbox(d, "i_subset", so_pontos=True), "lado": "esquerda"},
    {"n": 3, "caixa": lambda d: linhas(d, "292")},
    {"n": 4, "caixa": lambda d: linhas(d, "Adega em Alcobaça", "Alfândega Nova")}]),
 ("j_processing", [
    {"n": 1, "caixa": lambda d: toolbox_item(d, "Reprojetar camada")},
    {"n": 2, "caixa": lambda d: linhas(d, "Reprojetar camada (native")},
    {"n": 3, "caixa": lambda d: linhas(d, "INPUT:")}]),
 ("k_reprojetar", [
    {"n": 1, "caixa": lambda d: camada(d, "museus_tm06")},
    {"n": 2, "caixa": lambda d: linhas(d, "{'OUTPUT'")},
    {"n": 3, "caixa": lambda d: linhas(d, "EPSG:3763")}]),
 ("l_editar", [
    {"n": 1, "caixa": lambda d: linhas(d, "489 Museu Nacional dos Coches NULL")},
    {"n": 2, "caixa": lambda d: linhas(d, "1905")},
    {"n": 3, "caixa": lambda d: celula(d, "ano"), "lado": "baixo"}]),
 ("m_juntar", [
    {"n": 1, "caixa": lambda d: camada(d, "museus")},
    {"n": 2, "caixa": lambda d: linhas(d, "[('Lisboa'")},
    {"n": 3, "caixa": lambda d: linhas(d, "42")}]),
 ("n_continente", [
    {"n": 1, "caixa": lambda d: camada(d, "museus do continente")},
    {"n": 2, "caixa": lambda d: linhas(d, "554 512")}]),
 ("o_dissolver", [
    {"n": 1, "caixa": lambda d: camada(d, "distritos")},
    {"n": 2, "caixa": lambda d: mapa_bbox(d, "o_dissolver", so_continente=True),
     "lado": "esquerda"},
    {"n": 3, "caixa": lambda d: linhas(d, "18")}]),
 ("p_contar", [
    {"n": 1, "caixa": lambda d: camada(d, "museus por 1.000 km²")},
    {"n": 2, "caixa": lambda d: linhas(d, "Lisboa 123", "Bragança 7")},
    {"n": 3, "caixa": lambda d: linhas(d, "Total contado:")}]),
 ("q_cores", [
    {"n": 1, "caixa": lambda d: camada(d, "museus do continente", filhos=True)},
    {"n": 2, "caixa": lambda d: mapa_bbox(d, "q_cores"), "lado": "esquerda"}]),
 ("r_classes", [
    {"n": 1, "caixa": lambda d: camada(d, "museus por 1.000 km²", filhos=True)},
    {"n": 2, "caixa": lambda d: mapa_bbox(d, "r_classes"), "lado": "esquerda"}]),
 ("s_composicao", [
    {"n": 1, "caixa": lambda d: item_designer(d, "pagina", 6), "lado": "canto"}]),
 ("t_mapa", [
    {"n": 1, "caixa": lambda d: item_designer(d, "mapa", 5), "lado": "canto"}]),
 ("u_legenda", [
    {"n": 1, "caixa": lambda d: item_designer(d, "titulo", 3)},
    {"n": 2, "caixa": lambda d: item_designer(d, "legenda", 3)},
    {"n": 3, "caixa": lambda d: item_designer(d, "nota", 3)}]),
 ("v_exportar", [
    {"n": 1, "caixa": lambda d: linhas(d, "True", ordem=0)},
    {"n": 2, "caixa": lambda d: linhas(d, "True", ordem=1)}]),
 ("w_apendice", [
    {"n": 1, "caixa": lambda d: linhas(d, "/usr", ordem=0)},
    {"n": 2, "caixa": lambda d: linhas(d, "/usr/share/qgis")}]),
]

# Ordem das figuras na lição: a 24 é o mapa exportado, sem anotações.
NUMEROS = list(range(2, 24)) + [25]

if __name__ == "__main__":
    import os
    os.makedirs(SAIDA, exist_ok=True)
    zonas = json.load(open("zonas.json"))
    print(1, desenhar("captura.png", zonas, [
        {"n": 1, "caixa": lambda d: zona(d, "consola"), "lado": "canto"},
        {"n": 2, "caixa": lambda d: zona(d, "editor"), "lado": "canto"}],
        f"{SAIDA}/introducao-pyqgis-01.png"))
    for num, (nome, anot) in zip(NUMEROS, FIGURAS):
        d = json.load(open(f"{PASTA}/{nome}.json"))
        destino = f"{SAIDA}/introducao-pyqgis-{num:02d}.png"
        print(num, nome, desenhar(f"{PASTA}/{nome}.png", d, anot, destino))
    from pathlib import Path
    mapa = Image.open(Path.home() / "pyqgis-museus" / "mapa_museus.png").convert("RGB")
    f = 840 / mapa.height
    mapa.resize((round(mapa.width * f), 840), Image.LANCZOS).save(
        f"{SAIDA}/introducao-pyqgis-24.png")
    print(24, "mapa", round(mapa.width * f), 840)
