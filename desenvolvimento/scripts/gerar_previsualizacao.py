"""Gera uma pré-visualização HTML autónoma da lição, com as imagens embutidas."""
import base64, re, sys
import markdown
from pygments.formatters import HtmlFormatter

from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
ORIG = REPO / "licao" / "introducao-pyqgis.md"
IMGS = REPO / "images" / "introducao-pyqgis"
s = open(ORIG, encoding="utf-8").read()
_, fm, corpo = s.split("---", 2)
titulo = re.search(r'title: "(.*)"', fm).group(1)
autor = re.search(r"authors:\n- (.*)", fm).group(1)
corpo = corpo.replace("{% include toc.html %}", "")
corpo = re.sub(r"<!--.*?-->", "", corpo, flags=re.S)

def figura(m):
    attrs = dict(re.findall(r'(\w+)="((?:[^"\\]|\\.)*)"', m.group(1)))
    dados = base64.b64encode(open(f"{IMGS}/{attrs['filename']}", "rb").read()).decode()
    alt = attrs.get("alt", "").replace('"', "&quot;")
    return (f'<figure><img src="data:image/png;base64,{dados}" alt="{alt}">'
            f'<figcaption>{attrs["caption"]}</figcaption></figure>')

corpo = re.sub(r"\{% include figure\.html (.*?) %\}", figura, corpo)
corpo = corpo.replace("](/pt/", "](https://programminghistorian.org/pt/")
corpo = corpo.replace("](/assets/", "](https://programminghistorian.org/assets/")
html = markdown.markdown(corpo, extensions=["fenced_code", "tables", "footnotes", "codehilite", "toc"],
                         extension_configs={"codehilite": {"guess_lang": False, "css_class": "hl"},
                                            "footnotes": {"BACKLINK_TEXT": "↩"}})
css_codigo = HtmlFormatter(style="friendly").get_style_defs(".hl")
pagina = f"""<!DOCTYPE html>
<html lang="pt-PT"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo} (pré-visualização)</title>
<style>
body {{ font-family: Georgia, "Times New Roman", serif; color: #222; background: #fdfdfb;
       max-width: 46rem; margin: 0 auto; padding: 2rem 1.2rem 5rem; line-height: 1.6; font-size: 1.05rem; }}
.aviso {{ font-family: system-ui, sans-serif; font-size: .9rem; background: #eef3fb; border-left: 4px solid #1a56db;
          padding: .7rem 1rem; margin-bottom: 2rem; }}
h1 {{ font-size: 1.9rem; line-height: 1.25; margin-bottom: .2rem; }}
.autor {{ color: #555; margin-top: 0; }}
h2 {{ font-size: 1.45rem; margin-top: 2.4rem; border-bottom: 1px solid #ddd; padding-bottom: .2rem; }}
h3 {{ font-size: 1.15rem; margin-top: 1.8rem; }}
code {{ font-family: "DejaVu Sans Mono", Menlo, Consolas, monospace; font-size: .86em; background: #f1f1ec; padding: .05em .3em; border-radius: 3px; }}
pre {{ background: #f6f6f1; border: 1px solid #e2e2da; padding: .8rem 1rem; overflow-x: auto; border-radius: 4px; }}
pre code {{ background: none; padding: 0; font-size: .82rem; }}
.hl {{ background: #f6f6f1; }}
figure {{ margin: 1.6rem 0; text-align: center; }}
figure img {{ max-width: 100%; height: auto; border: 1px solid #ddd; }}
figcaption {{ font-family: system-ui, sans-serif; font-size: .88rem; color: #444; margin-top: .4rem; }}
table {{ border-collapse: collapse; font-size: .92rem; margin: 1rem 0; }}
th, td {{ border: 1px solid #ccc; padding: .3rem .6rem; text-align: left; vertical-align: top; }}
a {{ color: #1a56db; }}
.footnote {{ font-size: .9rem; border-top: 1px solid #ddd; margin-top: 3rem; }}
{css_codigo}
</style></head><body>
<p class="aviso">Pré-visualização para leitura. O ficheiro a enviar ao <em>Programming Historian</em> é o
<code>introducao-pyqgis.md</code>, com as imagens na pasta <code>images/introducao-pyqgis</code>.</p>
<h1>{titulo}</h1>
<p class="autor">{autor}</p>
{html}
</body></html>"""
destino = sys.argv[1]
open(destino, "w", encoding="utf-8").write(pagina)
print(destino, round(len(pagina) / 1e6, 1), "MB", pagina.count("<figure>"), "figuras")
