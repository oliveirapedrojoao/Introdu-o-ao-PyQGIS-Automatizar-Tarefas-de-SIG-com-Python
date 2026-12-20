"""Corre os blocos da lição pela ordem, num espaço de nomes que imita a consola."""
import os, sys, glob, traceback
os.environ["QT_QPA_PLATFORM"] = "offscreen"
from qgis.core import QgsApplication
app = QgsApplication([], False)
app.initQgis()
sys.path.append("/usr/share/qgis/python/plugins")
from processing.core.Processing import Processing
Processing.initialize()
ns = {}
exec("from qgis.core import *", ns)
class _Iface:  # substituto mínimo de iface fora da interface
    def setActiveLayer(self, camada): pass
    def zoomToActiveLayer(self): pass
ns["iface"] = _Iface()
for f in sorted(glob.glob(sys.argv[1] + "/b*.py")):
    print(f"\n===== {os.path.basename(f)} =====")
    try:
        exec(open(f, encoding="utf-8").read(), ns)
    except Exception:
        traceback.print_exc(); break
app.exitQgis()
