"""Genera el documento PDF a partir de resultados.json (lo escribe la última celda del notebook).

Uso (desde la raíz del repositorio, después de ejecutar el notebook):
    python informe/build_informe.py

Necesita jinja2 y Google Chrome (o Chromium) para imprimir el HTML a PDF. La fórmulas se
dibujan con KaTeX desde un CDN, así que la impresión necesita conexión a internet.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

from jinja2 import Environment, FileSystemLoader

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE = ROOT / "informe"
R = json.load(open(ROOT / "resultados.json", encoding="utf-8"))


def n(x, d=1):
    """Número con formato colombiano: 12.345,6."""
    s = f"{float(x):,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def cop(x_miles):
    """Precio en miles de COP -> pesos con separador de miles."""
    return n(round(float(x_miles) * 1000), 0)


CORTO = {
    "Celular gama media": "Galaxy A57", "Celular gama baja": "Galaxy A17", "Smartwatch": "Galaxy Watch 8",
    "Portatil gamer": "HP Victus", "Consola de videojuegos": "Switch 2", "Audifonos TWS": "JBL Tune Buds 2",
    "Ventilador de torre": "ventilador Samurai", "Licuadora": "licuadora Oster",
    "Cafetera espresso": "cafetera Hamilton Beach", "Tenis running": "Adidas Runfalcon", "Jean": "Levi's 501",
    "Chaqueta": "chaqueta University Club", "Maleta de viaje": "maleta Samsonite", "Set de construccion": "LEGO City",
    "TV 32in HD": "TV Challenger 32\"", "Freidora de aire": "freidora IMUSA",
}
ACENTOS = [("Portatil", "Portátil"), ("Audifonos", "Audífonos"), ("Colchon", "Colchón"), ("sabanas", "sábanas"),
           ("Bateria", "Batería"), ("Sofa", "Sofá"), ("construccion", "construcción"), ("Muneca", "Muñeca"),
           ("Linea", "Línea"), ("Pequenos", "Pequeños")]


def bonito(nombre):
    nombre = re.sub(r"(\d+)in\b", r'\1"', nombre)
    for a, b in ACENTOS:
        nombre = nombre.replace(a, b)
    return nombre


def corto(nombre):
    return CORTO.get(nombre, bonito(nombre))


def lista(nombres):
    nombres = [corto(x) for x in nombres]
    return ", ".join(nombres[:-1]) + " y " + nombres[-1] if len(nombres) > 1 else "".join(nombres)


# ------------------------------------------------------------------ cifras derivadas
A, B, D, C = R["A"], R["B"], R["decision"], {str(r["k"]): r for r in R["C"]}
P = R["pareto"]
bp = R["B_precios"]
desc1 = [r["desc_x1_%"] for r in bp]
desc_bd = [100 * r["d"] for r in bp]
par = {(int(r["k"]), round(r["extra_pct"])): r for r in P}
ratio = [C[k]["SA_veces_mas_lento"] for k in "123"]
plan2 = D["2"]["precios"]
con_desc2 = [p for p in plan2 if p["desc"] >= 0.5]
sin_desc2 = [p for p in plan2 if p["desc"] < 0.5]
prod = R["prod"]
g1 = {p["nombre"]: p["g1"] for p in prod}
perdedores = sorted([p for p in prod if p["g1"] <= 0], key=lambda p: p["g1"])
fuera3 = [x for x in R["decision"]["3"]["plan"]]
sel1 = A["1"]["sel"]
dif13 = [r["desc_x1_%"] - r["desc_x3_%"] for r in bp if r["desc_x3_%"] > 0]

drop2 = [v for k_, v in R["drop1"]["2"].items() if k_ in ("Ventilador de torre", "Licuadora", "Cafetera espresso")]

ctx = dict(
    drop2_min=min(drop2), drop2_max=max(drop2),
    w_vent=next(p["w"] for p in prod if p["nombre"] == "Ventilador de torre"),
    R=R, A=A, B=B, D=D, C=C, P=P, par=par, bp=bp, prod=prod, g1=g1, perdedores=perdedores,
    desc1_min=min(desc1), desc1_max=max(desc1), bd_min=min(desc_bd), bd_max=max(desc_bd),
    ratio_min=min(ratio), ratio_max=max(ratio), con_desc2=con_desc2, sin_desc2=sin_desc2,
    desc2_min=min(p["desc"] for p in con_desc2), desc2_max=max(p["desc"] for p in con_desc2),
    sel1=sel1, salen2=[x for x in sel1 if x not in A["2"]["sel"]],
    salen3=[x for x in A["2"]["sel"] if x not in A["3"]["sel"]], sel3=A["3"]["sel"],
    dif13_min=min(dif13), dif13_max=max(dif13), fuera3=[x for x in sel1 if x not in fuera3],
    sel_sorted=sorted(sel1, key=lambda x: -g1[x]),
    n_pos=sum(p["g1"] > 0 for p in prod), precio_min=min(p["p_hoy"] for p in prod), precio_max=max(p["p0"] for p in prod),
)

env = Environment(loader=FileSystemLoader(HERE), autoescape=False, trim_blocks=True, lstrip_blocks=True)
env.filters.update(n=n, cop=cop, corto=corto, bonito=bonito, lista=lista)
env.globals.update(corto=corto, lista=lista, n=n)
html = env.get_template("informe.html.j2").render(**ctx)
out_html = HERE / "informe.html"
out_html.write_text(html, encoding="utf-8")
print("HTML:", out_html.relative_to(ROOT))

candidatos = [os.environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium", shutil.which("google-chrome") or "",
              shutil.which("chromium") or "", shutil.which("chromium-browser") or ""]
chrome = next((c for c in candidatos if c and os.path.exists(c)), None)
if chrome is None:
    sys.exit("No encontré Chrome/Chromium: abra informe/informe.html en el navegador e imprima a PDF.")
pdf = ROOT / "Parcial2_BlackFriday.pdf"
subprocess.run([chrome, "--headless=new", "--no-pdf-header-footer", "--virtual-time-budget=20000",
                "--run-all-compositor-stages-before-draw", f"--print-to-pdf={pdf}", out_html.as_uri()],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("PDF:", pdf.relative_to(ROOT))
