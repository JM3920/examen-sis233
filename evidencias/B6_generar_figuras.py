# -*- coding: utf-8 -*-
"""Bloque 6 - Dos figuras generadas por script, y la tabla de trazabilidad figura -> script -> dato procesado -> dato crudo."""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import os, hashlib, csv
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from comun import RAIZ, PROC

EVID = os.path.join(RAIZ, "evidencias")
SEED = 20260621
ORDEN = ["ArcFace ResNet50 (preentrenado)", "LBPH (LBP 8x8)", "Eigenfaces (PCA)", "Fisherfaces (PCA + LDA)"]
ETIQ = {ORDEN[0]: "ArcFace ResNet50\n(preentrenado)", ORDEN[1]: "LBPH", ORDEN[2]: "Eigenfaces", ORDEN[3]: "Fisherfaces"}
COL = {ORDEN[0]: "#2F6FB0", ORDEN[1]: "#B7791F", ORDEN[2]: "#6B778C", ORDEN[3]: "#6B778C"}
rng = np.random.default_rng(SEED)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# ---------------- Figura 1: comparación principal con incertidumbre ----------------
L = pd.read_csv(os.path.join(PROC, "rendimiento_largo.csv"))
F = L[L["metrica"] == "f1"]
fig, ax = plt.subplots(figsize=(8.2, 4.4))
for k, m in enumerate(ORDEN):
    v = F[F["metodo"] == m].sort_values("seed")["valor"].values * 100
    boot = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(10000)])
    lo, hi = np.quantile(boot, [0.025, 0.975])
    y = len(ORDEN) - 1 - k
    ax.scatter(v, y + rng.uniform(-0.18, 0.18, len(v)), s=14, alpha=0.35, color=COL[m], linewidths=0, label="Un sorteo (n = 30)" if k == 0 else None)
    ax.errorbar(v.mean(), y, xerr=[[v.mean() - lo], [hi - v.mean()]], fmt="D", color="black", ms=6, capsize=4, lw=1.6,
                label="Media e IC 95 % (bootstrap)" if k == 0 else None)
    ax.text(v.mean(), y + 0.3, f"{v.mean():.1f} %", ha="center", fontsize=9)
ax.set_yticks(range(len(ORDEN))); ax.set_yticklabels([ETIQ[m] for m in ORDEN][::-1])
ax.set_xlim(-2, 105); ax.set_xlabel("F1-Score (%) con FAR calibrado a ≤ 1 % en validación")
ax.set_title("ArcFace preentrenado supera a los métodos clásicos con el mismo protocolo\n(LFW, 11 inscritos simulados, 30 sorteos)", fontsize=11)
ax.legend(loc="lower right", frameon=False, fontsize=9)
fig.text(0.01, 0.005, "Fuente: datos/procesados/rendimiento_largo.csv · script: src/06_generar_figuras.py", fontsize=7.5, color="gray")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(EVID, "B6_fig1.png"), dpi=170); plt.close(fig)

# ---------------- Figura 2: distribución de los datos (similitudes) ----------------
I = pd.read_csv(os.path.join(PROC, "intentos_tidy.csv"))
g = I[I["tipo_prueba"] == "real"]["similitud_coseno"].values
im = I[I["tipo_prueba"] == "impostor"]["similitud_coseno"].values
umb = I.groupby("seed")["umbral_similitud"].first()
fig, ax = plt.subplots(figsize=(8.2, 4.4))
bins = np.linspace(min(g.min(), im.min()), max(g.max(), im.max()), 70)
ax.hist(im, bins=bins, density=True, alpha=0.65, color="#2F6FB0", label=f"Impostores (n = {len(im):,})".replace(",", " "))
ax.hist(g, bins=bins, density=True, alpha=0.65, color="#D9772B", label=f"Inscritos (n = {len(g):,})".replace(",", " "))
ax.axvline(umb.median(), color="black", ls="--", lw=1.4, label=f"Umbral mediano de los 30 sorteos ({umb.median():.3f})")
ax.axvspan(umb.min(), umb.max(), color="gray", alpha=0.18, lw=0, label="Rango de umbrales (mín. a máx.)")
ax.set_xlabel("Similitud coseno entre el rostro y la plantilla más parecida (mayor = más parecido)"); ax.set_ylabel("Densidad")
ax.set_title("Las similitudes de inscritos e impostores casi no se solapan\n(todos los intentos de prueba de los 30 sorteos)", fontsize=11)
ax.legend(frameon=False, fontsize=9, loc="upper center")
fig.text(0.01, 0.005, "Fuente: datos/procesados/intentos_tidy.csv · script: src/06_generar_figuras.py", fontsize=7.5, color="gray")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(EVID, "B6_fig2.png"), dpi=170); plt.close(fig)


# ---------------- Trazabilidad con huellas ----------------
def sha(r):
    h = hashlib.sha256()
    with open(os.path.join(RAIZ, r), "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

crudos = "evidencias/B3_hashes_crudos.txt"
filas = [
    ("B6_fig1.png", "src/06_generar_figuras.py", "datos/procesados/rendimiento_largo.csv", "datos/procesados/rendimiento_largo.csv <- resultados/benchmark_por_sorteo.csv <- src/03_benchmark.py <- datos/crudos/lfw_funneled/ (3 023 JPG; huellas en " + crudos + ")"),
    ("B6_fig2.png", "src/06_generar_figuras.py", "datos/procesados/intentos_tidy.csv", "datos/procesados/intentos_tidy.csv <- resultados/log_intentos_todos.csv <- src/02_evaluar.py <- resultados/embeddings_lfw20.npz <- src/01_extraer_embeddings.py <- datos/crudos/lfw_funneled/ (huellas en " + crudos + ")"),
]
with open(os.path.join(EVID, "B6_trazabilidad.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["figura", "sha256_figura", "script", "sha256_script", "dato_procesado", "sha256_dato_procesado", "cadena_hasta_el_dato_crudo", "sha256_lista_de_huellas_del_crudo"])
    for fig, sc, dp, cadena in filas:
        w.writerow([fig, sha("evidencias/" + fig), sc, sha(sc), dp, sha(dp), cadena, sha(crudos) if os.path.exists(os.path.join(RAIZ, crudos)) else "pendiente: ejecutar herramientas/hash_crudos.py"])
print("figuras y trazabilidad listas")
