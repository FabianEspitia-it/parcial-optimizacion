# Parcial 2 aplicado — Escenario 2: Black Friday

Decisión única: qué productos promocionar (Bloque A) y a qué precio (Bloque B), con SA vs PuLP y Pareto (Bloque C) y estrés de demanda ×2 / ×3.

## Cómo correr

```bash
python3 -m venv .venv
.venv/bin/pip install pulp numpy scipy matplotlib pandas jupyter nbconvert
.venv/bin/jupyter nbconvert --to notebook --execute --inplace Parcial2_BlackFriday.ipynb
```

(O abrir `Parcial2_BlackFriday.ipynb` en Jupyter / VS Code / Colab y ejecutar todo. Tarda alrededor de 1 minuto.)

## Archivos

- `Parcial2_BlackFriday.ipynb`: notebook entregable, ya ejecutado.
- `black_friday.py`: código fuente en celdas `# %%`.
- `build_notebook.py`: regenera el notebook desde el `.py`.
- `figuras/`: figuras que usa el documento.
