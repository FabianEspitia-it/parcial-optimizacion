# Parcial 2 aplicado — Escenario 2: Black Friday

Decisión única: qué productos promocionar (Bloque A) y a qué precio (Bloque B), revisadas juntas (sección 3b), con SA vs PuLP y Pareto (Bloque C) y estrés de demanda ×2 / ×3.

## Cómo correr

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/jupyter nbconvert --to notebook --execute --inplace Parcial2_BlackFriday.ipynb
.venv/bin/python informe/build_informe.py   # opcional: regenera el PDF desde resultados.json
```

(O abrir `Parcial2_BlackFriday.ipynb` en Jupyter / VS Code y ejecutar todo, tras instalar `requirements.txt`; en Colab, correr antes `!pip install "pulp<4" highspy`. Tarda alrededor de 1 minuto.)

- PuLP debe ser 3.x: con PuLP 4 cambia la API de `LpVariable` y el notebook falla.
- El notebook usa CBC (incluido en PuLP) si corre en la máquina y, si no, HiGHS (`highspy`). El CBC que trae PuLP para macOS es x86 y no arranca en Mac con chip Apple sin Rosetta.
- Generar el PDF necesita Google Chrome o Chromium y conexión a internet (las fórmulas se dibujan con KaTeX desde un CDN).

## Archivos

- `Parcial2_BlackFriday.ipynb`: notebook entregable, ya ejecutado. Su última celda escribe `resultados.json`.
- `Parcial2_BlackFriday.pdf`: documento entregable.
- `informe/informe.html.j2` y `informe/build_informe.py`: plantilla y script que generan el PDF a partir de `resultados.json` y `figuras/`.
- `figuras/`: figuras que usa el documento.
