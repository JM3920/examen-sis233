# -*- coding: utf-8 -*-
"""Copia resultados/benchmark_por_sorteo.csv a evidencias/B4_resultados_brutos.csv, tal como salió del artefacto,
añadiendo al final las columnas fecha_ejecucion y commit (no se altera ninguna otra columna)."""
import csv, datetime, os, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fecha = sys.argv[1] if len(sys.argv) > 1 else datetime.datetime.now().isoformat(timespec="seconds")
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=RAIZ).stdout.strip()
with open(os.path.join(RAIZ, "resultados", "benchmark_por_sorteo.csv"), encoding="utf-8-sig", newline="") as f:
    filas = list(csv.reader(f))
filas[0] += ["fecha_ejecucion", "commit"]
for r in filas[1:]:
    r += [fecha, commit]
os.makedirs(os.path.join(RAIZ, "evidencias"), exist_ok=True)
with open(os.path.join(RAIZ, "evidencias", "B4_resultados_brutos.csv"), "w", encoding="utf-8", newline="") as o:
    csv.writer(o).writerows(filas)
print("B4_resultados_brutos.csv:", len(filas) - 1, "filas | commit", commit[:10], "|", fecha)
