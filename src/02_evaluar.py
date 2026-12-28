# -*- coding: utf-8 -*-
"""
Paso 2 - Evaluación biométrica en modo abierto (11 "trabajadores" inscritos + impostores no inscritos).

Protocolo (réplica del protocolo de la Semana 4, con LFW como dataset provisional):
  - 11 identidades inscritas por sorteo (como los 11 trabajadores en planilla); el resto son impostores no inscritos.
  - Inscripción: 5 imágenes por persona -> plantilla = promedio de embeddings.
  - Validación (calibrar umbral): 5 imágenes genuinas por persona + impostores de identidades DISTINTAS a las de prueba.
  - Prueba: hasta 20 imágenes genuinas por persona + impostores de otras identidades (identidades disjuntas con validación).
  - Decisión: aceptar si la mayor similitud coseno con las plantillas >= umbral. Umbral calibrado en validación con FAR <= FAR_OBJ.
  - Se repite con N_SEMILLAS sorteos distintos y se reporta media, desviación e IC 95 %.
Definiciones: VP = genuino aceptado con identidad correcta; FN = genuino rechazado o mal identificado;
              FP = impostor aceptado; VN = impostor rechazado. FAR = FP/(FP+VN); FRR = genuinos rechazados / genuinos.
"""
import os, json, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from comun import RES as OUT
EMB = os.environ.get("EMBEDDINGS", os.path.join(OUT, "embeddings_lfw20.npz"))
EXCLUIR = os.environ.get("EXCLUIR_MARCADAS")     # ruta de imagenes_tidy.csv: excluye las imágenes con excluir_sensibilidad=1
os.makedirs(OUT, exist_ok=True)
N_ENROLL, N_GAL, N_VAL, MAX_TEST, MAX_IMP = 11, 5, 5, 20, 10
FAR_OBJ = 0.01
N_SEMILLAS = 30

z = np.load(EMB, allow_pickle=True)
E, L, B, names = z["emb"], z["label"], z["brillo"], z["names"]
if EXCLUIR:
    import pandas as pd
    t = pd.read_csv(EXCLUIR)
    t = t[t["estado"] == "ok"].reset_index(drop=True)
    assert len(t) == len(L)
    mantener = (t["excluir_sensibilidad"].values == 0)
    E, L, B = E[mantener], L[mantener], B[mantener]
    print("Sensibilidad: se excluyen", int((~mantener).sum()), "imágenes marcadas")
tercil = np.quantile(B, [1 / 3, 2 / 3])
def banda(b):
    return 0 if b < tercil[0] else (1 if b < tercil[1] else 2)
BANDAS = ["brillo bajo", "brillo medio", "brillo alto"]
ids_all = np.array([i for i in np.unique(L) if (L == i).sum() >= N_GAL + N_VAL + 2])
by_id = {i: np.where(L == i)[0] for i in ids_all}

def template(idx):
    t = E[idx].mean(axis=0)
    return t / np.linalg.norm(t)

def pick_threshold(gen_scores, imp_scores):
    # umbral más bajo (mayor aceptación) cuyo FAR en validación sea <= FAR_OBJ
    cand = np.unique(np.concatenate([gen_scores, imp_scores]))
    cand.sort()
    for t in cand:
        if (imp_scores >= t).mean() <= FAR_OBJ:
            return float(t)
    return float(cand[-1]) + 1e-6

def run(seed, keep_log=False):
    rng = np.random.default_rng(seed)
    enrolled = rng.choice(ids_all, N_ENROLL, replace=False)
    others = np.array([i for i in ids_all if i not in enrolled])
    rng.shuffle(others)
    imp_val_ids, imp_test_ids = others[: len(others) // 2], others[len(others) // 2:]
    T, gal_idx, val_g, test_g = [], [], [], []
    for k, pid in enumerate(enrolled):
        idx = rng.permutation(by_id[pid])
        gal, val, test = idx[:N_GAL], idx[N_GAL:N_GAL + N_VAL], idx[N_GAL + N_VAL:N_GAL + N_VAL + MAX_TEST]
        T.append(template(gal)); val_g += [(i, k) for i in val]; test_g += [(i, k) for i in test]
    T = np.array(T)
    def imp_pool(ids):
        out = []
        for pid in ids:
            out += list(rng.permutation(by_id[pid])[:MAX_IMP])
        return np.array(out)
    imp_val, imp_test = imp_pool(imp_val_ids), imp_pool(imp_test_ids)
    def score(idx):
        S = E[idx] @ T.T
        return S.max(axis=1), S.argmax(axis=1)
    gv_idx = np.array([i for i, _ in val_g]); gv_s, _ = score(gv_idx)
    iv_s, _ = score(imp_val)
    thr = pick_threshold(gv_s, iv_s)
    gt_idx = np.array([i for i, _ in test_g]); gt_true = np.array([k for _, k in test_g])
    gt_s, gt_pred = score(gt_idx)
    it_s, it_pred = score(imp_test)
    acc_gen = gt_s >= thr
    correct = acc_gen & (gt_pred == gt_true)
    mis = acc_gen & (gt_pred != gt_true)
    rej = ~acc_gen
    acc_imp = it_s >= thr
    VP, FN = int(correct.sum()), int(rej.sum() + mis.sum())
    FP, VN = int(acc_imp.sum()), int((~acc_imp).sum())
    res = dict(seed=seed, umbral=thr, VP=VP, FN=FN, FP=FP, VN=VN, rechazados=int(rej.sum()), malidentificados=int(mis.sum()),
               n_genuinos=len(gt_idx), n_impostores=len(imp_test))
    n = VP + FN + FP + VN
    res["accuracy"] = (VP + VN) / n
    res["precision"] = VP / (VP + FP) if VP + FP else float("nan")
    res["recall"] = VP / (VP + FN)
    res["f1"] = 2 * res["precision"] * res["recall"] / (res["precision"] + res["recall"])
    res["especificidad"] = VN / (VN + FP)
    res["FAR"] = FP / (FP + VN)
    res["FRR"] = rej.sum() / len(gt_idx)
    res["MIR"] = mis.sum() / len(gt_idx)
    # desagregado por brillo
    for b in range(3):
        mg = np.array([banda(B[i]) == b for i in gt_idx]); mi = np.array([banda(B[i]) == b for i in imp_test])
        res[f"FRR_b{b}"] = float(rej[mg].mean()) if mg.sum() else float("nan")
        res[f"FAR_b{b}"] = float(acc_imp[mi].mean()) if mi.sum() else float("nan")
        res[f"n_gen_b{b}"] = int(mg.sum()); res[f"n_imp_b{b}"] = int(mi.sum())
    pooled = (gt_s, it_s)
    log = None
    if keep_log:
        log = []
        k = 1
        for (i, kk), s, p, a in zip(test_g, gt_s, gt_pred, acc_gen):
            log.append([k, "real", f"U{kk+1:02d}", f"U{p+1:02d}" if a else "NO_ENCONTRADO", f"{1-s:.4f}", f"{1-thr:.4f}",
                        "aceptado" if a else "rechazado", f"{B[i]:.1f}"]); k += 1
        for i, s, p, a in zip(imp_test, it_s, it_pred, acc_imp):
            log.append([k, "impostor", "EXT", f"U{p+1:02d}" if a else "NO_ENCONTRADO", f"{1-s:.4f}", f"{1-thr:.4f}",
                        "aceptado" if a else "rechazado", f"{B[i]:.1f}"]); k += 1
    return res, pooled, log

results, G, I = [], [], []
log0, log_todos = None, []
for s in range(N_SEMILLAS):
    r, (g, i), lg = run(s, keep_log=True)
    results.append(r); G.append(g); I.append(i)
    log_todos += [[s] + fila for fila in lg]
    if s == 0: log0 = lg
G, I = np.concatenate(G), np.concatenate(I)

# ---------- resumen ----------
def stat(key):
    v = np.array([r[key] for r in results], dtype=float)
    v = v[~np.isnan(v)]
    m, sd = v.mean(), v.std(ddof=1)
    ci = 1.96 * sd / np.sqrt(len(v))
    return m, sd, m - ci, m + ci

keys = ["accuracy", "precision", "recall", "f1", "especificidad", "FAR", "FRR", "MIR", "umbral"] + \
       [f"FRR_b{b}" for b in range(3)] + [f"FAR_b{b}" for b in range(3)]
summary = {k: dict(zip(["media", "sd", "ic95_inf", "ic95_sup"], stat(k))) for k in keys}
tot = {k: int(sum(r[k] for r in results)) for k in ["VP", "FN", "FP", "VN", "rechazados", "malidentificados", "n_genuinos", "n_impostores"]}

# ROC global
thr_grid = np.linspace(min(G.min(), I.min()), max(G.max(), I.max()), 600)
tpr = np.array([(G >= t).mean() for t in thr_grid]); far = np.array([(I >= t).mean() for t in thr_grid])
frr = 1 - tpr
auc = float(np.trapezoid(tpr[::-1], far[::-1]))
ieer = int(np.argmin(np.abs(far - frr))); eer = float((far[ieer] + frr[ieer]) / 2)
summary["AUC"] = auc; summary["EER"] = eer; summary["EER_umbral"] = float(thr_grid[ieer])
summary["parametros"] = dict(N_ENROLL=N_ENROLL, N_GAL=N_GAL, N_VAL=N_VAL, MAX_TEST=MAX_TEST, MAX_IMP=MAX_IMP,
                             FAR_OBJ=FAR_OBJ, N_SEMILLAS=N_SEMILLAS, tercil_brillo=[float(x) for x in tercil])
summary["totales_30_sorteos"] = tot
summary["tiempos_ms_cpu"] = dict(deteccion_media=float(z["t_det_ms"].mean()), embedding_medio=float(z["t_emb_ms"].mean()),
                                  total_medio=float(z["t_det_ms"].mean() + z["t_emb_ms"].mean()), p95_total=float(np.quantile(z["t_det_ms"] + z["t_emb_ms"], 0.95)))
summary["dataset"] = dict(n_imagenes_con_rostro=int(len(L)), n_personas=int(len(ids_all)))
json.dump(summary, open(os.path.join(OUT, "resumen_evaluacion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

with open(os.path.join(OUT, "resultados_por_sorteo.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(results[0].keys())); w.writeheader(); w.writerows(results)
with open(os.path.join(OUT, "log_intentos_sorteo0.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["intento_id", "tipo_prueba", "id_verdadero", "id_predicho", "distancia_coseno", "umbral_distancia", "decision", "brillo_recorte"])
    w.writerows(log0)

with open(os.path.join(OUT, "log_intentos_todos.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["seed", "intento_id", "tipo_prueba", "id_verdadero", "id_predicho", "distancia_coseno", "umbral_distancia", "decision", "brillo_recorte"])
    w.writerows(log_todos)

# ---------- figuras ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
ax[0].plot(far * 100, tpr * 100, lw=2); ax[0].plot([0, 100], [0, 100], "--", c="gray", lw=1)
ax[0].set_xscale("symlog", linthresh=0.1); ax[0].set_xlabel("FAR (%)"); ax[0].set_ylabel("Genuinos aceptados (%)")
ax[0].set_title(f"Curva ROC (AUC = {auc:.4f}, EER = {eer*100:.2f} %)")
ax[1].hist(I, bins=60, alpha=.6, label="Impostores", density=True); ax[1].hist(G, bins=60, alpha=.6, label="Genuinos", density=True)
ax[1].axvline(summary["umbral"]["media"], c="k", ls="--", label=f"Umbral medio calibrado ({summary['umbral']['media']:.3f})")
ax[1].set_xlabel("Similitud coseno (mayor = más parecido)"); ax[1].set_title("Distribución de puntajes"); ax[1].legend(fontsize=8)
ax[2].plot(thr_grid, far * 100, label="FAR"); ax[2].plot(thr_grid, frr * 100, label="FRR")
ax[2].set_xlabel("Umbral de similitud"); ax[2].set_ylabel("%"); ax[2].set_title("FAR y FRR según el umbral"); ax[2].legend()
plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig1_roc_distribuciones.png"), dpi=150); plt.close()

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
cm = np.array([[tot["VP"], tot["FN"]], [tot["FP"], tot["VN"]]]) / N_SEMILLAS
im = ax[0].imshow(cm, cmap="Blues")
for (i, j), v in np.ndenumerate(cm): ax[0].text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=12)
ax[0].set_xticks([0, 1]); ax[0].set_xticklabels(["Aceptado correcto", "Rechazado o mal id."]); ax[0].set_yticks([0, 1]); ax[0].set_yticklabels(["Genuino", "Impostor"])
ax[0].set_title("Matriz de confusión (promedio por sorteo)")
x = np.arange(3); wd = .38
ax[1].bar(x - wd / 2, [summary[f"FRR_b{b}"]["media"] * 100 for b in range(3)], wd, label="FRR")
ax[1].bar(x + wd / 2, [summary[f"FAR_b{b}"]["media"] * 100 for b in range(3)], wd, label="FAR")
ax[1].set_xticks(x); ax[1].set_xticklabels(BANDAS); ax[1].set_ylabel("%"); ax[1].set_title("Desagregado por brillo del rostro (proxy de iluminación)"); ax[1].legend()
plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig2_confusion_brillo.png"), dpi=150); plt.close()

print(json.dumps({k: (round(v["media"], 4) if isinstance(v, dict) and "media" in v else v) for k, v in summary.items() if k not in ("parametros",)}, ensure_ascii=False, indent=1, default=str)[:2500])
