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
