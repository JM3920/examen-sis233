# -*- coding: utf-8 -*-
"""Regenera todos los resultados y figuras desde datos/crudos/ (semillas fijas dentro de cada script).
Uso:  python ejecutar_todo.py        (en un entorno limpio con requirements.txt y modelos/descargar_modelos.py ya ejecutado)
Tarda unos 25 minutos en una CPU de 4 núcleos."""
import os, subprocess, sys, time
RAIZ = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(RAIZ, "src")

def correr(nombre, args=(), env=None, etiqueta=None):
    t0 = time.time(); print(f"\n=== {etiqueta or nombre} ===", flush=True)
    e = dict(os.environ, PYTHONIOENCODING="utf-8", **(env or {}))
    r = subprocess.run([sys.executable, os.path.join(S, nombre), *args], cwd=S, env=e)
    if r.returncode:
        sys.exit(f"falló {nombre} ({r.returncode})")
    print(f"--- {time.time() - t0:.0f} s", flush=True)

R1, R2 = os.path.join(RAIZ, "resultados_S1"), os.path.join(RAIZ, "resultados_S2")
# Principal
correr("01_extraer_embeddings.py"); correr("02_evaluar.py"); correr("03_benchmark.py")
correr("05_preparar_analizar.py", ["preparar"])
# S1: regla alternativa del rostro (mayor confianza)
e1 = dict(REGLA_ROSTRO="maxconf", RESULTADOS=R1)
correr("01_extraer_embeddings.py", env=e1, etiqueta="S1 · 01"); correr("02_evaluar.py", env=e1, etiqueta="S1 · 02"); correr("03_benchmark.py", env=e1, etiqueta="S1 · 03")
# S2: exclusión de las imágenes marcadas (solo ArcFace)
e2 = dict(RESULTADOS=R2, EMBEDDINGS=os.path.join(RAIZ, "resultados", "embeddings_lfw20.npz"), EXCLUIR_MARCADAS=os.path.join(RAIZ, "datos", "procesados", "imagenes_tidy.csv"))
correr("02_evaluar.py", env=e2, etiqueta="S2 · 02")
correr("05_preparar_analizar.py", ["analizar"])
# las huellas del crudo deben existir antes de las figuras: la tabla de trazabilidad las enlaza
if subprocess.run([sys.executable, os.path.join(RAIZ, "herramientas", "hash_crudos.py")], cwd=RAIZ, env=dict(os.environ, PYTHONIOENCODING="utf-8")).returncode:
    sys.exit("falló hash_crudos.py")
correr("06_generar_figuras.py")

# Evidencias que dependen del código y del commit
import shutil
H = os.path.join(RAIZ, "herramientas")
for h in ("brutos_con_commit.py",):
    r = subprocess.run([sys.executable, os.path.join(H, h)], cwd=RAIZ, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    if r.returncode:
        sys.exit(f"falló {h}")
shutil.copy(os.path.join(S, "05_preparar_analizar.py"), os.path.join(RAIZ, "evidencias", "B5_preparar_analizar.py"))
shutil.copy(os.path.join(S, "06_generar_figuras.py"), os.path.join(RAIZ, "evidencias", "B6_generar_figuras.py"))
print("\nListo.")
