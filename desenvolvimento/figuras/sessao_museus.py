"""Corre a lição dos museus na consola do QGIS e grava uma captura por figura."""
import os, json, traceback
from qgis.PyQt.QtCore import QTimer, Qt, QPoint, QRect
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import (QToolBar, QDockWidget, QApplication, QToolButton,
                                 QPushButton, QLineEdit, QTreeView, QTableView)
from qgis.core import QgsSettings, QgsProject, QgsPointXY
from qgis.utils import iface

OUT = os.environ.get("SAIDA", os.path.join(os.getcwd(), "museus"))
os.makedirs(OUT, exist_ok=True)
LOG = open(OUT + "/erros.log", "w")
L, A = 1150, 1000
CODIGO = os.environ.get("CODIGO", os.path.join(os.getcwd(), "..", "codigo"))

def safe(f):
    def g(*a):
        try:
            return f(*a)
        except Exception:
            traceback.print_exc(file=LOG); LOG.flush()
    return g

s = QgsSettings()
for k, v in (("codeEditor/fontsize", 12), ("codeEditor/fontfamily", "DejaVu Sans Mono")):
    s.setValue(k, v, QgsSettings.Gui); s.setValue(k, v)
s.setValue("pythonConsole/tabScripts", [])
s.setValue("qgis/dockAttributeTable", True)
s.setValue("qgis/dockAttributeTable", True, QgsSettings.App)


def linhas_de(nome):
    """Linhas de um bloco tal como se escrevem na consola: sem linhas vazias
    ao nível de topo, com uma linha vazia depois de cada bloco indentado."""
    texto = open(f"{CODIGO}/{nome}.py", encoding="utf-8").read().rstrip("\n").split("\n")
    out = []
    for i, l in enumerate(texto):
        if l.strip() == "":
            if out and out[-1].startswith(" ") and out[-1] != "":
                out.append("")
            continue
        if out and out[-1].startswith("    ") and not l.startswith(" ") and not l.startswith(")") \
                and not l.startswith("]") and not l.startswith("}"):
            # fim de um bloco indentado sem linha vazia: fechar
            pass
        out.append(l)
    if out and out[-1].startswith(" ") and not out[-1].strip().startswith((")", "]", "}")):
        out.append("")
    return out

PASSOS = [
 ("a_primeiros", ["b01"], [], []),
 ("b_pasta", ["b02"], [], []),
 ("c_csv", ["b03"], ["esperar"], []),
 ("d_gpkg", ["b04"], ["esperar"], []),
 ("e_src", ["b05"], [], []),
 ("f_percorrer", ["b06"], [], []),
 ("g_contar", ["b07"], [], []),
 ("h_expressao", ["b08"], ["consola_media"], ["repor_consola_acao"]),
 ("i_subset", ["b09"], ["esperar"], []),
 ("j_processing", ["b10"], ["toolbox", "scroll_ajuda"], ["fechar_toolbox"]),
 ("k_reprojetar", ["b11"], [], []),
 ("l_editar", ["b12"], ["tabela"], ["fechar_tabela"]),
 ("m_juntar", ["b13"], [], []),
 ("n_continente", ["b14"], [], []),
 ("o_dissolver", ["b15"], ["esperar"], []),
 (None, ["b16", "b17"], [], []),
 ("p_contar", ["b18"], ["consola_alta"], ["repor_consola_acao"]),
 ("q_cores", ["b19", "b20"], ["expandir_legendas"], []),
 ("r_classes", ["b21"], ["expandir_legendas"], []),
 ("s_composicao", ["b22"], ["abrir_designer", "designer_zoom"], []),
 ("t_mapa", ["b23"], ["designer_zoom"], []),
 ("u_legenda", ["b24"], ["designer_zoom"], []),
 ("v_exportar", ["b25"], [], ["fechar_designer"]),
 ("w_apendice", ["apendice"], [], []),
]

DESIGNER = {"nome": {"s_composicao", "t_mapa", "u_legenda"}}

# No bloco b09, a captura é feita antes das duas últimas instruções (filtro ativo).
CORTE = {"b09": 2}

fila = []
for nome, blocos, antes, depois in PASSOS:
    if nome:
        fila.append(("limpar", nome))
    resto = []
    for b in blocos:
        ls = linhas_de(b)
        if b in CORTE:
            ls, resto = ls[:-CORTE[b]], ls[-CORTE[b]:]
        for l in ls:
            fila.append(("linha", l))
    for a in antes:
        fila.append(("acao", a))
    if nome:
        fila.append(("captar", nome))
    for l in resto:
        fila.append(("linha", l))
    for a in depois:
        fila.append(("acao", a))
fila.append(("fim", None))
json.dump(fila, open(OUT + "/fila.json", "w"), ensure_ascii=False, indent=0)

ESTADO = {}
import time as _t
T0 = _t.time()
TEMPOS = open(OUT + "/tempos.log", "w")

def con():
    from console import console as c
    return c._console.console

@safe
def setup():
    w = iface.mainWindow()
    w.setGeometry(0, 0, L, A)
    iface.newProject(False)
    from qgis.core import Qgis, QgsMarkerSymbol, QgsFillSymbol
    estilo = QgsProject.instance().styleSettings()
    estilo.setRandomizeDefaultSymbolColor(False)
    estilo.setDefaultSymbol(Qgis.SymbolType.Marker, QgsMarkerSymbol.createSimple(
        {"name": "circle", "color": "#d7301f", "size": "2.2",
         "outline_color": "white", "outline_width": "0.3"}))
    estilo.setDefaultSymbol(Qgis.SymbolType.Fill, QgsFillSymbol.createSimple(
        {"color": "#efebe4", "outline_color": "#8f8f8f", "outline_width": "0.15"}))
    w.setCorner(Qt.BottomLeftCorner, Qt.BottomDockWidgetArea)
    w.setCorner(Qt.BottomRightCorner, Qt.BottomDockWidgetArea)
    for tb in w.findChildren(QToolBar):
        tb.setVisible(tb.objectName() in ("mFileToolBar", "mPluginToolBar"))
    for d in w.findChildren(QDockWidget):
        d.setVisible(d.objectName() == "Layers")
    barras = {tb.objectName(): tb for tb in w.findChildren(QToolBar)}
    for nome in ("mFileToolBar", "mPluginToolBar"):
        tb = barras[nome]
        w.removeToolBar(tb); w.addToolBar(Qt.TopToolBarArea, tb); tb.show()
    iface.mapCanvas().setCanvasColor(QColor("white"))
    iface.actionShowPythonDialog().trigger()
    QTimer.singleShot(1500, passo2)

@safe
def passo2():
    w = iface.mainWindow()
    c = con()
    docks = {d.objectName(): d for d in w.findChildren(QDockWidget)}
    lay = docks["Layers"]
    w.removeDockWidget(lay); w.addDockWidget(Qt.LeftDockWidgetArea, lay); lay.show()
    c.showEditorButton.setChecked(False)
    try:
        c.toggleEditor(False)
    except Exception:
        traceback.print_exc(file=LOG)
    from qgis.PyQt.Qsci import QsciScintilla
    for wid in (c.shellOut, c.shell):
        wid.setWhitespaceVisibility(QsciScintilla.WsInvisible)
    QTimer.singleShot(600, passo3)

@safe
def passo3():
    w = iface.mainWindow()
    docks = {d.objectName(): d for d in w.findChildren(QDockWidget)}
    w.resizeDocks([docks["PythonConsole"]], [500], Qt.Vertical)
    w.resizeDocks([docks["Layers"]], [240], Qt.Horizontal)
    sp = con().splitter
    tot = sum(sp.sizes())
    sp.setSizes([tot - 34, 34])
    QTimer.singleShot(800, proximo)

ESPERA_LINHA = {"processing.run(": 1500}

@safe
def proximo():
    if not fila:
        return
    tipo, arg = fila.pop(0)
    if tipo != "linha":
        print(round(__import__("time").time() - T0, 1), tipo, arg, file=TEMPOS, flush=True)
    sh = con().shell
    if tipo == "limpar":
        con().shellOut.clearConsole()
        QTimer.singleShot(300, proximo)
    elif tipo == "linha":
        sh.append(arg); sh.moveCursorToEnd(); sh.entered()
        QTimer.singleShot(250 if "processing.run" not in arg else 1500, proximo)
    elif tipo == "acao":
        espera = globals()["acao_" + arg]() or 800
        QTimer.singleShot(espera, proximo)
    elif tipo == "captar":
        QTimer.singleShot(2500, lambda: captar(arg))
    elif tipo == "fim":
        QTimer.singleShot(800, QApplication.instance().quit)

# ---------- ações ----------
@safe
def acao_toolbox():
    w = iface.mainWindow()
    d = w.findChild(QDockWidget, "ProcessingToolbox")
    lay = w.findChild(QDockWidget, "Layers")
    w.removeDockWidget(d); w.addDockWidget(Qt.LeftDockWidgetArea, d)
    w.splitDockWidget(lay, d, Qt.Vertical); d.show()
    w.resizeDocks([lay, d], [150, 700], Qt.Vertical)
    caixa = [e for e in d.findChildren(QLineEdit) if e.isVisible()]
    if caixa:
        caixa[0].setText("reproj")
    ESTADO["toolbox"] = d
    QTimer.singleShot(600, lambda: selecionar_reprojetar(d))
    return 1800

@safe
def selecionar_reprojetar(d):
    arv = d.findChild(QTreeView)
    arv.expandAll()
    m = arv.model()
    from qgis.PyQt.QtCore import QModelIndex
    def andar(pai):
        for k in range(m.rowCount(pai)):
            ix = m.index(k, 0, pai)
            if str(m.data(ix) or "").startswith("Reprojetar camada"):
                arv.setCurrentIndex(ix); return True
            if andar(ix):
                return True
        return False
    andar(QModelIndex())

@safe
def acao_fechar_toolbox():
    ESTADO["toolbox"].hide()
    return 600

@safe
def acao_scroll_ajuda():
    so = con().shellOut
    for n in range(so.lines()):
        if so.text(n).startswith(">>> from qgis import processing"):
            so.setFirstVisibleLine(n - 1)
            break
    return 600

@safe
def acao_tabela():
    w = iface.mainWindow()
    camada = [l for l in QgsProject.instance().mapLayers().values() if l.name() == "museus_tm06"][0]
    iface.showAttributeTable(camada, "\"nome\" = 'Museu Nacional dos Coches'")
    QTimer.singleShot(1200, arrumar_tabela)
    return 2600

@safe
def arrumar_tabela():
    w = iface.mainWindow()
    for d in w.findChildren(QDockWidget):
        if "museus_tm06" in d.windowTitle() and d.isVisible():
            ESTADO["tabela"] = d
            w.removeDockWidget(d); w.addDockWidget(Qt.TopDockWidgetArea, d); d.show()
            w.resizeDocks([d], [175], Qt.Vertical)
            return
    # sem doca: janela própria
    for t in QApplication.topLevelWidgets():
        if t.isVisible() and "museus_tm06" in t.windowTitle():
            ESTADO["tabela"] = t

@safe
def acao_fechar_tabela():
    t = ESTADO.pop("tabela", None)
    if t:
        t.close()
    QTimer.singleShot(400, repor_consola)
    return 1200

@safe
def repor_consola():
    w = iface.mainWindow()
    w.resizeDocks([w.findChild(QDockWidget, "PythonConsole")], [500], Qt.Vertical)

@safe
def acao_expandir_legendas():
    vista = iface.layerTreeView()
    vista.expandAll()
    return 600

@safe
def acao_abrir_designer():
    comp = QgsProject.instance().layoutManager().layoutByName("Museus por distrito")
    d = iface.openLayoutDesigner(comp)
    ESTADO["designer"] = d
    win = d.window()
    win.setGeometry(0, 0, L, A)
    win.show(); win.raise_()
    QTimer.singleShot(800, lambda: d.view().zoomFull())
    QTimer.singleShot(1800, lambda: d.view().zoomFull())
    return 2600

@safe
def acao_designer_zoom():
    d = ESTADO["designer"]
    d.layout().refresh()
    QTimer.singleShot(500, lambda: d.view().zoomFull())
    return 2500


@safe
def acao_esperar():
    return 2500

@safe
def acao_fechar_designer():
    d = ESTADO.pop("designer", None)
    if d:
        d.window().close()
    return 1200


@safe
def acao_consola_alta():
    w = iface.mainWindow()
    w.resizeDocks([w.findChild(QDockWidget, "PythonConsole")], [640], Qt.Vertical)
    def rolar():
        so = con().shellOut
        for n in range(so.lines()):
            if so.text(n).startswith("Lisboa "):
                so.setFirstVisibleLine(n)
                break
    QTimer.singleShot(700, rolar)
    return 1500

@safe
def acao_repor_consola_acao():
    repor_consola()
    return 800


@safe
def acao_rolar_nacionais():
    so = con().shellOut
    for n in range(so.lines()):
        if so.text(n).startswith("Museu Nacional da Imprensa"):
            so.setFirstVisibleLine(max(n - 1, 0))
            break
    return 800


@safe
def acao_consola_media():
    w = iface.mainWindow()
    w.resizeDocks([w.findChild(QDockWidget, "PythonConsole")], [580], Qt.Vertical)
    return 1500

# ---------- captura ----------
def geo(widget, w):
    p = widget.mapTo(w, QPoint(0, 0))
    return [p.x(), p.y(), widget.width(), widget.height()]

def rect_em(widget, r, w):
    p = widget.mapTo(w, r.topLeft())
    return [p.x(), p.y(), r.width(), r.height()]

@safe
def captar(nome):
    w = iface.mainWindow()
    info = {}
    if nome in DESIGNER["nome"]:
        d = ESTADO["designer"]
        win = d.window()
        win.grab().save(f"{OUT}/{nome}.png")
        info["janela"] = [win.width(), win.height()]
        vista = d.view()
        comp = d.layout()
        def cena(r):
            poli = vista.mapFromScene(r)
            b = poli.boundingRect()
            return rect_em(vista.viewport(), b, win)
        info["pagina"] = cena(comp.pageCollection().page(0).sceneBoundingRect())
        itens = {}
        from qgis.core import (QgsLayoutItemMap, QgsLayoutItemLabel, QgsLayoutItemLegend,
                               QgsLayoutItemScaleBar)
        for it in comp.items():
            if isinstance(it, QgsLayoutItemMap):
                itens["mapa"] = cena(it.sceneBoundingRect())
            elif isinstance(it, QgsLayoutItemLegend):
                itens["legenda"] = cena(it.sceneBoundingRect())
            elif isinstance(it, QgsLayoutItemScaleBar):
                itens["escala"] = cena(it.sceneBoundingRect())
            elif isinstance(it, QgsLayoutItemLabel):
                chave = "nota" if it.text().startswith("Dados") else "titulo"
                itens[chave] = cena(it.sceneBoundingRect())
        info["itens"] = itens
        json.dump(info, open(f"{OUT}/{nome}.json", "w"), ensure_ascii=False, indent=1)
        QTimer.singleShot(300, proximo)
        return
    w.grab().save(f"{OUT}/{nome}.png")
    info["janela"] = [w.width(), w.height()]
    c = con()
    so = c.shellOut
    info["shellOut"] = geo(so, w)
    from qgis.PyQt.Qsci import QsciScintilla
    vp = so.viewport()
    linhas = []
    for n in range(so.lines()):
        pos = so.SendScintilla(QsciScintilla.SCI_POSITIONFROMLINE, n)
        y = so.SendScintilla(QsciScintilla.SCI_POINTYFROMPOSITION, 0, pos)
        x = so.SendScintilla(QsciScintilla.SCI_POINTXFROMPOSITION, 0, pos)
        fim = so.SendScintilla(QsciScintilla.SCI_GETLINEENDPOSITION, n)
        xf = so.SendScintilla(QsciScintilla.SCI_POINTXFROMPOSITION, 0, fim)
        yf = so.SendScintilla(QsciScintilla.SCI_POINTYFROMPOSITION, 0, fim)
        p = vp.mapTo(w, QPoint(x, y)); pf = vp.mapTo(w, QPoint(xf, yf))
        linhas.append({"n": n, "texto": so.text(n).rstrip("\n"), "x": p.x(), "y": p.y(),
                       "xfim": pf.x(), "yfim": pf.y()})
    info["linhas"] = linhas
    info["altura_linha"] = so.SendScintilla(QsciScintilla.SCI_TEXTHEIGHT, 0)
    canvas = iface.mapCanvas()
    info["canvas"] = geo(canvas, w)
    t = canvas.getCoordinateTransform()
    from qgis.core import QgsCoordinateTransform, QgsCoordinateReferenceSystem
    ct = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"),
                                QgsProject.instance().crs(), QgsProject.instance())
    pts = {}
    cp = canvas.mapTo(w, QPoint(0, 0))
    for chave, (x, y) in {"lisboa": (-9.14, 38.72), "porto": (-8.61, 41.15),
                          "coimbra": (-8.43, 40.21)}.items():
        q = t.transform(ct.transform(QgsPointXY(x, y)))
        pts[chave] = [cp.x() + q.x(), cp.y() + q.y()]
    info["pontos"] = pts
    vista = iface.layerTreeView()
    modelo = vista.model()
    camadas = {}
    for no in QgsProject.instance().layerTreeRoot().findLayers():
        idx = vista.node2index(no)
        r = vista.visualRect(idx)
        filhos = []
        for k in range(modelo.rowCount(idx)):
            rf = vista.visualRect(modelo.index(k, 0, idx))
            filhos.append(rect_em(vista.viewport(), rf, w))
        camadas[no.name()] = {"linha": rect_em(vista.viewport(), r, w), "filhos": filhos,
                              "visivel": no.isVisible()}
    info["camadas"] = camadas
    sb = w.statusBar()
    for b in sb.findChildren(QToolButton) + sb.findChildren(QPushButton):
        if "EPSG" in (b.text() or ""):
            info["src_projeto"] = geo(b, w) + [b.text()]
    import sip
    tb = ESTADO.get("toolbox")
    if tb and not sip.isdeleted(tb) and tb.isVisible():
        arv = tb.findChild(QTreeView)
        m = arv.model()
        achados = []
        def andar(pai):
            for k in range(m.rowCount(pai)):
                ix = m.index(k, 0, pai)
                txt = str(m.data(ix) or "")
                if "eproje" in txt:
                    achados.append([txt, rect_em(arv.viewport(), arv.visualRect(ix), w)])
                andar(ix)
        from qgis.PyQt.QtCore import QModelIndex
        andar(QModelIndex())
        info["toolbox"] = {"doca": geo(tb, w), "itens": achados}
    tab = ESTADO.get("tabela")
    if tab and not sip.isdeleted(tab) and tab.isVisible() and nome == "l_editar":
        tv = [v for v in tab.findChildren(QTableView) if v.isVisible()]
        if tv:
            tv = tv[0]; m = tv.model()
            cols = {str(m.headerData(k, Qt.Horizontal)): k for k in range(m.columnCount())}
            info["tabela"] = {"geo": geo(tab, w), "colunas": list(cols)}
            if "ano" in cols:
                info["tabela"]["ano"] = rect_em(tv.viewport(), tv.visualRect(m.index(0, cols["ano"])), w)
            if "nome" in cols:
                info["tabela"]["nome"] = rect_em(tv.viewport(), tv.visualRect(m.index(0, cols["nome"])), w)
            info["tabela"]["linha0"] = rect_em(tv.viewport(), QRect(0, tv.rowViewportPosition(0), tv.viewport().width(), tv.rowHeight(0)), w)
    json.dump(info, open(f"{OUT}/{nome}.json", "w"), ensure_ascii=False, indent=1)
    QTimer.singleShot(300, proximo)

QTimer.singleShot(2500, setup)
