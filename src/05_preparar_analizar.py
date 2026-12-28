# -*- coding: utf-8 -*-
"""
Bloque 5 - Preparación y análisis.   Uso:
  python 05_preparar_analizar.py preparar   -> datos tidy + marcas de anomalías + bitácora
  python 05_preparar_analizar.py analizar   -> pruebas con IC y tamaño del efecto + sensibilidad

REGLAS DECLARADAS ANTES DE VER LOS RESULTADOS DE ESTE EXAMEN (se conservan sin cambios):
  E1. Solo participan personas con >= 20 imágenes en LFW (regla del protocolo de la Semana 4).
  E2. Una imagen sin rostro detectado no genera vector y se excluye de la evaluación (se registra, no se borra).
  M1-M5. Marcas de anomalía (NO borran nada): varios rostros detectados, rostro elegido distinto del de mayor
         confianza, brillo atípico (Tukey), caja de rostro atípica (Tukey) y tiempo atípico (Tukey extremo).
  S2. Para el análisis de sensibilidad se excluyen las imágenes con M1-M4.
Pregunta (P): con el mismo protocolo, ¿el F1 de ArcFace preentrenado supera al de los métodos clásicos, y se
cumplen los límites de FAR <= 1 % y FRR <= 5 % (HE3)?   La HE2 (afinamiento) no se puede analizar: no existe el afinamiento.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import os, sys, json, csv, datetime
import numpy as np
import pandas as pd
from scipy import stats
from comun import RAIZ, RES, PROC

EVID = os.path.join(RAIZ, "evidencias")
RES_S1 = os.path.join(RAIZ, "resultados_S1")
RES_S2 = os.path.join(RAIZ, "resultados_S2")
N_BOOT, SEED_BOOT = 10000, 20260621
ARC, LBPH, EIGEN, FISHER = "ArcFace ResNet50 (preentrenado)", "LBPH (LBP 8x8)", "Eigenfaces (PCA)", "Fisherfaces (PCA + LDA)"
LIM_FAR, LIM_FRR = 0.01, 0.05
os.makedirs(PROC, exist_ok=True); os.makedirs(EVID, exist_ok=True)
AHORA = lambda: datetime.datetime.now().isoformat(timespec="seconds")


def tukey(x, k=1.5):
    q1, q3 = np.nanquantile(x, [0.25, 0.75]); iqr = q3 - q1
    return (x < q1 - k * iqr) | (x > q3 + k * iqr), (float(q1 - k * iqr), float(q3 + k * iqr))


# ============================ a) PREPARAR ============================
def preparar():
    B = []
    def log(paso, accion, entrada, salida, antes, despues, just):
        B.append(dict(paso=paso, fecha_hora=AHORA(), accion=accion, entrada=entrada, salida=salida,
                      filas_antes=antes, filas_despues=despues, justificacion=just))
    raw = pd.read_csv(os.path.join(RES, "extraccion_log.csv"))
    n0 = len(raw)
    log(1, "Lectura del registro de extracción (una fila por imagen cruda)", "resultados/extraccion_log.csv", "memoria", n0, n0,
        "Fuente única de las variables por imagen; el dato crudo (JPG) no se modifica.")
    t = raw.rename(columns={"idx": "img_id", "score_deteccion": "score_deteccion", "caja_ancho_px": "caja_ancho_px"}).copy()
    dup = int(t["archivo"].duplicated().sum())
    log(2, "Comprobación de duplicados por nombre de archivo", "archivo", "memoria", n0, n0 - dup,
        f"{dup} duplicados; los nombres LFW son únicos por persona e índice.")
    num = ["n_caras", "score_deteccion", "caja_ancho_px", "caja_alto_px", "elegida_es_maxconf", "brillo_recorte", "t_deteccion_ms", "t_embedding_ms"]
    for c in num:
        t[c] = pd.to_numeric(t[c], errors="coerce")
    t["t_total_ms"] = t["t_deteccion_ms"] + t["t_embedding_ms"]
    log(3, "Formato tidy: una fila por imagen, una columna por variable, tipos numéricos", "extraccion_log.csv", "imagenes_tidy.csv", n0, len(t),
        "Cada variable es una columna y cada observación (imagen) una fila (Wickham, 2014).")
    ok = t["estado"] == "ok"
    t["m_sin_rostro"] = (~ok).astype(int)
    t["m_multi_rostro"] = ((t["n_caras"] > 1) & ok).astype(int)
    t["m_elegido_no_maxconf"] = ((t["elegida_es_maxconf"] == 0) & ok).astype(int)
    f, lim_b = tukey(t.loc[ok, "brillo_recorte"].values); t["m_brillo_atipico"] = 0; t.loc[ok, "m_brillo_atipico"] = f.astype(int)
    f, lim_c = tukey(t.loc[ok, "caja_ancho_px"].values); t["m_caja_atipica"] = 0; t.loc[ok, "m_caja_atipica"] = f.astype(int)
    f, lim_t = tukey(t.loc[ok, "t_total_ms"].values, 3.0); t["m_tiempo_atipico"] = 0; t.loc[ok, "m_tiempo_atipico"] = f.astype(int)
    for col, nom, lim in [("m_sin_rostro", "sin rostro detectado (E2)", None), ("m_multi_rostro", "más de un rostro detectado", None),
                          ("m_elegido_no_maxconf", "rostro central distinto del de mayor confianza", None),
                          ("m_brillo_atipico", "brillo del recorte atípico (Tukey 1.5 IQR)", lim_b),
                          ("m_caja_atipica", "ancho de caja atípico (Tukey 1.5 IQR)", lim_c),
                          ("m_tiempo_atipico", "tiempo de cómputo atípico (Tukey 3 IQR)", lim_t)]:
        log(4, f"Marca (no se borra): {nom}", "imagenes_tidy.csv", col, n0, n0,
            f"{int(t[col].sum())} imágenes marcadas" + (f"; límites {lim[0]:.1f} a {lim[1]:.1f}" if lim else "") + ". Criterio fijado antes del análisis.")
    t["excluir_evaluacion"] = t["m_sin_rostro"]
    t["excluir_sensibilidad"] = ((t["m_sin_rostro"] + t["m_multi_rostro"] + t["m_elegido_no_maxconf"] + t["m_brillo_atipico"] + t["m_caja_atipica"]) > 0).astype(int)
    log(5, "Exclusión para la evaluación principal", "excluir_evaluacion", "imagenes_tidy.csv", n0, n0 - int(t["excluir_evaluacion"].sum()),
        "Solo se excluye lo que no tiene vector (E2).")
    log(6, "Marca de exclusión para el análisis de sensibilidad S2", "excluir_sensibilidad", "imagenes_tidy.csv", n0, n0 - int(t["excluir_sensibilidad"].sum()),
        "Se retiran, solo en S2, las imágenes con marcas de calidad o de ambigüedad de rostro (M1-M4).")
    cuenta = t.groupby("persona").size()
    log(7, "Control de personas elegibles", "persona", "-", int(cuenta.shape[0]), int((cuenta >= 20).sum()),
        "Todas las personas conservadas tienen >= 20 imágenes (E1).")
    t.to_csv(os.path.join(PROC, "imagenes_tidy.csv"), index=False, encoding="utf-8")
    t.to_csv(os.path.join(EVID, "B5_datos_procesados.csv"), index=False, encoding="utf-8")
    # rendimiento por sorteo en formato largo
    bm = pd.read_csv(os.path.join(RES, "benchmark_por_sorteo.csv"))
    largo = bm.melt(id_vars=["metodo", "regla", "seed"], var_name="metrica", value_name="valor")
    largo.to_csv(os.path.join(PROC, "rendimiento_largo.csv"), index=False, encoding="utf-8")
    log(8, "Formato largo del rendimiento por sorteo", "resultados/benchmark_por_sorteo.csv", "rendimiento_largo.csv", len(bm), len(largo),
        "Una fila por método, sorteo y métrica.")
    it = pd.read_csv(os.path.join(RES, "log_intentos_todos.csv"))
    it["similitud_coseno"] = 1 - it["distancia_coseno"]
    it["umbral_similitud"] = 1 - it["umbral_distancia"]
    it.to_csv(os.path.join(PROC, "intentos_tidy.csv"), index=False, encoding="utf-8")
    log(9, "Registro de intentos en formato tidy con la similitud (1 − distancia)", "resultados/log_intentos_todos.csv", "intentos_tidy.csv", len(it), len(it),
        "Una fila por intento; se conservan todos los intentos, también los rechazados (regla del protocolo de la Semana 4).")
    pd.DataFrame(B).to_csv(os.path.join(EVID, "B5_bitacora.csv"), index=False, encoding="utf-8")
    print("preparado:", len(t), "imágenes;", int(t["excluir_sensibilidad"].sum()), "marcadas para S2")


# ============================ b) ANALIZAR ============================
def hl(x):
    x = np.asarray(x); w = (x[:, None] + x[None, :]) / 2
    return float(np.median(w[np.triu_indices(len(x))]))


def boot_ci(x, stat, rng):
    x = np.asarray(x); n = len(x)
    v = np.array([stat(x[rng.integers(0, n, n)]) for _ in range(N_BOOT)])
    return float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))


def holm(p):
    p = np.asarray(p); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def cargar(directorio):
    return pd.read_csv(os.path.join(directorio, "benchmark_por_sorteo.csv"))


def diferencias(bm, otro, metrica):
    a = bm[bm["metodo"] == ARC].sort_values("seed")[metrica].values
    b = bm[bm["metodo"] == otro].sort_values("seed")[metrica].values
    return a - b


def comparar(bm, rng, metrica="f1"):
    filas, ps = [], []
    for otro in (LBPH, EIGEN, FISHER):
        d = diferencias(bm, otro, metrica) * 100
        n = len(d)
        sh = stats.shapiro(d)
        w = stats.wilcoxon(d, alternative="two-sided")
        wp = float(np.sum(stats.rankdata(np.abs(d))[d > 0])); wm = float(np.sum(stats.rankdata(np.abs(d))[d < 0]))
        rrb = (wp - wm) / (wp + wm) if (wp + wm) > 0 else 0.0
        lo, hi = boot_ci(d, hl, rng)
        tci = stats.t.interval(0.95, n - 1, loc=d.mean(), scale=stats.sem(d))
        filas.append(dict(analisis=f"P: ArcFace − {otro}, {metrica.upper()} (puntos porcentuales)", n=n, estimacion=hl(d), ic95_inf=lo, ic95_sup=hi,
                          estimador="mediana de Hodges-Lehmann de las diferencias por sorteo; IC bootstrap percentil (10 000)",
                          media_dif=float(d.mean()), ic95_t_inf=float(tci[0]), ic95_t_sup=float(tci[1]),
                          prueba="Wilcoxon de rangos con signo (bilateral)", estadistico=float(w.statistic), p_valor=float(w.pvalue),
                          tamano_efecto_tipo="correlación biserial por rangos (r) y d_z de Cohen", tamano_efecto=rrb, d_z=float(d.mean() / d.std(ddof=1)),
                          supuesto_normalidad_shapiro_p=float(sh.pvalue)))
        ps.append(float(w.pvalue))
    for f, ph in zip(filas, holm(ps)):
        f["p_holm"] = float(ph)
    return filas


def contra_limite(res_df, col, limite, alt, rng, nombre):
    x = res_df[col].values.astype(float); n = len(x)
    d = x - limite
    w = stats.wilcoxon(d, alternative=alt)
    lo, hi = boot_ci(x * 100, np.mean, rng)
    tci = stats.t.interval(0.95, n - 1, loc=x.mean() * 100, scale=stats.sem(x * 100))
    sh = stats.shapiro(d)
    return dict(analisis=f"HE3: {nombre} frente al límite de {limite*100:.0f} % (%)", n=n, estimacion=float(x.mean() * 100), ic95_inf=lo, ic95_sup=hi,
                estimador="media de los 30 sorteos; IC bootstrap percentil (10 000)", media_dif=float((x.mean() - limite) * 100),
                ic95_t_inf=float(tci[0]), ic95_t_sup=float(tci[1]),
                prueba=f"Wilcoxon de una muestra contra el límite ({'FAR > límite' if alt == 'greater' else 'FRR < límite'})",
                estadistico=float(w.statistic), p_valor=float(w.pvalue), p_holm=np.nan,
                tamano_efecto_tipo="diferencia con el límite (pp) y d de Cohen", tamano_efecto=float((x.mean() - limite) * 100),
                d_z=float(d.mean() / d.std(ddof=1)), supuesto_normalidad_shapiro_p=float(sh.pvalue))


def clopper(k, n):
    lo = stats.beta.ppf(0.025, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return float(lo * 100), float(hi * 100)


def resumen_escenario(directorio, nombre, descr, n_imag, con_bench=True):
    r = pd.read_csv(os.path.join(directorio, "resultados_por_sorteo.csv"))
    rng = np.random.default_rng(SEED_BOOT)
    far_lo, far_hi = boot_ci(r["FAR"].values * 100, np.mean, rng)
    frr_lo, frr_hi = boot_ci(r["FRR"].values * 100, np.mean, rng)
    fila = dict(escenario=nombre, descripcion=descr, n_imagenes=n_imag, f1_arcface_pct=float(r["f1"].mean() * 100),
                FAR_pct=float(r["FAR"].mean() * 100), FAR_ic95=f"{far_lo:.2f} a {far_hi:.2f}", FRR_pct=float(r["FRR"].mean() * 100), FRR_ic95=f"{frr_lo:.2f} a {frr_hi:.2f}",
                cumple_FAR_1pct="demostrado (IC superior < 1 %)" if far_hi < 1 else "no demostrado (el IC llega a 1 % o más)", cumple_FRR_5pct="demostrado (IC superior < 5 %)" if frr_hi < 5 else "no demostrado")
    if con_bench:
        bm = cargar(directorio)
        d = diferencias(bm, LBPH, "f1") * 100
        lo, hi = boot_ci(d, hl, np.random.default_rng(SEED_BOOT))
        fila.update(dif_f1_arcface_menos_lbph_pp=hl(d), dif_ic95=f"{lo:.1f} a {hi:.1f}", arcface_supera_a_lbph="sí" if lo > 0 else "no")
    else:
        fila.update(dif_f1_arcface_menos_lbph_pp=np.nan, dif_ic95="no recalculado (el benchmark no se re-ejecutó en S2)", arcface_supera_a_lbph="no evaluado")
    return fila


def analizar():
    rng = np.random.default_rng(SEED_BOOT)
    bm = cargar(RES)
    res = pd.read_csv(os.path.join(RES, "resultados_por_sorteo.csv"))
    filas = comparar(bm, rng, "f1") + comparar(bm, rng, "rank1")
    # Holm sobre las 6 comparaciones (3 métodos clásicos x 2 métricas), como declara B4_diseno_experimental.md
    for f, ph in zip(filas, holm([f["p_valor"] for f in filas])):
        f["p_holm"] = float(ph)
    filas.append(contra_limite(res, "FAR", LIM_FAR, "greater", rng, "FAR"))
    filas.append(contra_limite(res, "FRR", LIM_FRR, "less", rng, "FRR"))
    tot = json.load(open(os.path.join(RES, "resumen_evaluacion.json"), encoding="utf-8"))["totales_30_sorteos"]
    for nom, k, n in (("FAR acumulada (FP / impostores)", tot["FP"], tot["n_impostores"]), ("FRR acumulada (rechazados / genuinos)", tot["rechazados"], tot["n_genuinos"])):
        lo, hi = clopper(k, n)
        filas.append(dict(analisis=f"HE3: {nom}, IC exacto de Clopper-Pearson (%)", n=n, estimacion=100 * k / n, ic95_inf=lo, ic95_sup=hi,
                          estimador="proporción acumulada de los 30 sorteos (los intentos se reutilizan entre sorteos: IC optimista)",
                          prueba="no aplica", p_valor=np.nan, tamano_efecto_tipo="no aplica"))
    out = pd.DataFrame(filas)
    out.insert(0, "id", range(1, len(out) + 1))
    out.to_csv(os.path.join(EVID, "B5_resultados.csv"), index=False, encoding="utf-8")
    tidy = pd.read_csv(os.path.join(PROC, "imagenes_tidy.csv"))
    sens = [resumen_escenario(RES, "BASE", "Regla del rostro central (principal)", len(tidy) - int(tidy["excluir_evaluacion"].sum())),
            resumen_escenario(RES_S1, "S1", "Regla alternativa: rostro de mayor confianza (la de la corrida inicial)", len(tidy) - int(tidy["excluir_evaluacion"].sum())),
            resumen_escenario(RES_S2, "S2", "Se excluyen las imágenes con marcas M1-M4 (solo ArcFace)", len(tidy) - int(tidy["excluir_sensibilidad"].sum()), con_bench=False)]
    base = sens[0]
    for s in sens:
        cambia = []
        if s["escenario"] != "BASE":
            if s["cumple_FAR_1pct"] != base["cumple_FAR_1pct"]: cambia.append("FAR")
            if s["cumple_FRR_5pct"] != base["cumple_FRR_5pct"]: cambia.append("FRR")
            if s["arcface_supera_a_lbph"] not in (base["arcface_supera_a_lbph"], "no evaluado"): cambia.append("comparación ArcFace-LBPH")
        s["cambia_la_conclusion"] = "—" if s["escenario"] == "BASE" else ("sí: " + ", ".join(cambia) if cambia else "no")
    pd.DataFrame(sens).to_csv(os.path.join(EVID, "B5_sensibilidad.csv"), index=False, encoding="utf-8")
    print(out[["analisis", "estimacion", "ic95_inf", "ic95_sup", "p_valor", "tamano_efecto"]].to_string())
    print(pd.DataFrame(sens).T.to_string())


if __name__ == "__main__":
    {"preparar": preparar, "analizar": analizar}[sys.argv[1]]()
