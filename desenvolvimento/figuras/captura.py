"""Abre o QGIS com a consola e o editor de Python e grava uma captura da janela."""
import os, traceback, json
from qgis.PyQt.QtCore import QTimer, Qt
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QToolBar, QDockWidget, QApplication
from qgis.core import QgsSettings, QgsProject
from qgis.utils import iface

OUT = os.environ.get("SAIDA", os.getcwd())
LOG = open(OUT + "/erros.log", "w")
L, A = int(os.environ.get("LARG", "840")), int(os.environ.get("ALT", "620"))

def safe(f):
    def g(*a):
        try:
            return f(*a)
        except Exception:
            traceback.print_exc(file=LOG); LOG.flush()
    return g

s = QgsSettings()
for k, v in (("codeEditor/fontsize", int(os.environ.get("FONTE", "10"))),
             ("codeEditor/fontfamily", "DejaVu Sans Mono")):
    s.setValue(k, v, QgsSettings.Gui); s.setValue(k, v)

def con():
    from console import console as c
    return c._console.console

@safe
def setup():
    w = iface.mainWindow()
    w.setGeometry(0, 0, L, A)
    iface.newProject(False)
    w.setCorner(Qt.BottomLeftCorner, Qt.BottomDockWidgetArea)
    w.setCorner(Qt.BottomRightCorner, Qt.BottomDockWidgetArea)
    for tb in w.findChildren(QToolBar):
        tb.setVisible(tb.objectName() in os.environ.get("BARRAS", "mFileToolBar,mPluginToolBar").split(","))
    for d in w.findChildren(QDockWidget):
        d.setVisible(d.objectName() == "Layers")
    barras = {tb.objectName(): tb for tb in w.findChildren(QToolBar)}
    for nome in ("mFileToolBar", "mPluginToolBar"):
        tb = barras[nome]
        w.removeToolBar(tb)
        w.addToolBar(Qt.TopToolBarArea, tb)
        tb.show()
    iface.mapCanvas().setCanvasColor(QColor("white"))
    iface.actionShowPythonDialog().trigger()
    QTimer.singleShot(1500, passo2)

@safe
def passo2():
    w = iface.mainWindow()
    c = con()
    info = {"attrs": [a for a in dir(c) if not a.startswith("__")]}
    json.dump(info, open(OUT + "/attrs.json", "w"), indent=0)
    docks = {d.objectName(): d for d in w.findChildren(QDockWidget)}
    lay = docks["Layers"]
    w.removeDockWidget(lay)
    w.addDockWidget(Qt.LeftDockWidgetArea, lay)
    lay.show()
    # editor
    c.showEditorButton.setChecked(True)
    try:
        c.toggleEditor(True)
    except Exception:
        traceback.print_exc(file=LOG)
    caminho = os.environ["FICHEIRO"]
    c.tabEditorWidget.newTabEditor(tabName=os.path.basename(caminho), filename=caminho)
    QTimer.singleShot(1000, passo3)

@safe
def passo3():
    w = iface.mainWindow()
    c = con()
    # fecha separadores vazios do editor, deixa só o ficheiro
    tw = c.tabEditorWidget
    for i in reversed(range(tw.count())):
        if "primeiros" not in tw.tabText(i):
            try:
                tw._removeTab(i)
            except Exception:
                tw.removeTab(i)
    docks = {d.objectName(): d for d in w.findChildren(QDockWidget)}
    w.resizeDocks([docks["PythonConsole"]], [int(os.environ.get("ALTCONSOLA", "330"))], Qt.Vertical)
    w.resizeDocks([docks["Layers"]], [int(os.environ.get("LARGCAMADAS", "200"))], Qt.Horizontal)
    sp = c.splitterEditor
    tot = sum(sp.sizes())
    r = float(os.environ.get("RAZAO", "0.5")); sp.setSizes([int(tot * r), tot - int(tot * r)])
    from qgis.PyQt.Qsci import QsciScintilla
    ed = tw.currentWidget()
    for wid in [c.shellOut, c.shell] + [x for x in ed.findChildren(QsciScintilla)]:
        wid.setWhitespaceVisibility(QsciScintilla.WsInvisible)
    c.shellOut.clearConsole()
    QTimer.singleShot(500, lambda: escrever(["projeto = QgsProject.instance()",
                                             "print(projeto.crs().authid())"]))

@safe
def escrever(linhas):
    sh = con().shell
    if not linhas:
        QTimer.singleShot(1200, captar)
        return
    sh.append(linhas[0]); sh.moveCursorToEnd(); sh.entered()
    QTimer.singleShot(600, lambda: escrever(linhas[1:]))

@safe
def captar():
    w = iface.mainWindow()
    tw = con().tabEditorWidget
    ed = tw.currentWidget()
    w.grab().save(OUT + "/captura.png")
    # geometria das zonas, para as anotações
    def geo(widget):
        p = widget.mapTo(w, widget.rect().topLeft())
        return [p.x(), p.y(), widget.width(), widget.height()]
    c = con()
    zonas = {"consola": geo(c.shellOutWidget) if hasattr(c, "shellOutWidget") else None,
             "shellout": geo(c.shellOut), "shell": geo(c.shell),
             "editor": geo(tw), "splitter": geo(c.splitterEditor)}
    json.dump(zonas, open(OUT + "/zonas.json", "w"), indent=1)
    QTimer.singleShot(500, QApplication.instance().quit)

QTimer.singleShot(2500, setup)
