# -*- coding: utf-8 -*-
"""
Paso 3 - Benchmark comparativo de extractores faciales con EL MISMO protocolo de 02_evaluar.py.

Todos los métodos usan los mismos rostros alineados (YuNet, 112x112), los mismos 30 sorteos, las mismas
imágenes de inscripción / validación / prueba y la misma regla de calibración (FAR <= 1 % en validación).
Solo cambia cómo se convierte el rostro en un vector y cómo se compara:

  - ArcFace ResNet50 (preentrenado)      vectores de embeddings_lfw20.npz, similitud coseno
  - ArcFace MobileFaceNet (opcional)     si existe C:/ml/models/w600k_mbf.onnx
  - SFace (opcional)                     si existe C:/ml/models/face_recognition_sface_2021dec.onnx
  - Eigenfaces  (PCA)                    PCA ajustado solo con inscripción + impostores de validación
  - Fisherfaces (PCA + LDA)              igual, más LDA con las etiquetas de inscripción
  - LBPH        (histogramas LBP 8x8)    sin entrenamiento; distancia chi-cuadrado
  (Eigenfaces y Fisherfaces se prueban con distancia coseno y euclidiana)

Para los métodos clásicos se prueban dos reglas (plantilla promedio y vecino más cercano) y se informa
la mejor de cada uno, lo que FAVORECE a los clásicos frente a ArcFace.
Salida: salidas/benchmark.json, salidas/benchmark_por_sorteo.csv, salidas/benchmark_stdout.txt
"""
import csv
import json
import os
import sys
import time

import cv2
import numpy as np
from comun import RES, MODELOS, detector, listar, leer_bgr, elegir, alinear
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = RES
M = MODELOS
N_ENROLL, N_GAL, N_VAL, MAX_TEST, MAX_IMP = 11, 5, 5, 20, 10
FAR_OBJ, N_SEMILLAS = 0.01, 30
ARC_TEMPLATE = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                         [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float32)

LOG = []


def decir(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s, flush=True)


# ---------- 1. rostros alineados (mismo detector y misma regla que 01_extraer_embeddings.py) ----------
def recortes():
    det = detector()
    items = listar()
    names = sorted({p for p, _, _ in items})
    crops, labels = [], []
    for persona, _, ruta in items:
        bgr = leer_bgr(ruta)
        det.setInputSize((bgr.shape[1], bgr.shape[0]))
        _, faces = det.detect(bgr)
        if faces is None or len(faces) == 0:
            continue
        f = elegir(faces, bgr.shape)
        crops.append(alinear(bgr, f[4:14].reshape(5, 2)))
        labels.append(names.index(persona))
    return np.array(crops), np.array(labels)


# ---------- 2. extractores ----------
def normalizar(X):
    return X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)


def vectores_onnx(crops, ruta, escala, media, swap):
    net = cv2.dnn.readNetFromONNX(ruta)
    out, t = [], []
    for c in crops:
        t0 = time.perf_counter()
        net.setInput(cv2.dnn.blobFromImage(c, escala, (112, 112), media, swapRB=swap))
        out.append(net.forward().flatten().astype(np.float32))
        t.append((time.perf_counter() - t0) * 1000)
    return normalizar(np.array(out)), float(np.mean(t))


def grises(crops):
    return np.array([cv2.equalizeHist(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)) for c in crops])


def lbph(gray, celdas=8):
    """Histogramas de patrones binarios locales (radio 1, 8 vecinos) en una rejilla celdas x celdas."""
    t0 = time.perf_counter()
    H = []
    for g in gray:
        c = g[1:-1, 1:-1]
        vecinos = [g[:-2, :-2], g[:-2, 1:-1], g[:-2, 2:], g[1:-1, 2:], g[2:, 2:], g[2:, 1:-1], g[2:, :-2], g[1:-1, :-2]]
        code = np.zeros(c.shape, np.uint8)
        for k, v in enumerate(vecinos):
            code |= ((v >= c) << k).astype(np.uint8)
        hist = []
        for fila in np.array_split(code, celdas, axis=0):
            for celda in np.array_split(fila, celdas, axis=1):
                h = np.bincount(celda.ravel(), minlength=256).astype(np.float32)
                hist.append(h / h.sum())
        H.append(np.concatenate(hist))
    return np.array(H, np.float32), (time.perf_counter() - t0) * 1000 / len(gray)


# ---------- 3. protocolo (idéntico a 02_evaluar.py: mismos sorteos) ----------
def particion(L, seed):
    ids_all = np.unique(L)
    by_id = {i: np.where(L == i)[0] for i in ids_all}
    rng = np.random.default_rng(seed)
    enrolled = rng.choice(ids_all, N_ENROLL, replace=False)
    others = np.array([i for i in ids_all if i not in enrolled])
    rng.shuffle(others)
    val_ids, test_ids = others[: len(others) // 2], others[len(others) // 2:]
    gal, val_g, test_g = [], [], []
    for k, pid in enumerate(enrolled):
        idx = rng.permutation(by_id[pid])
        gal.append(idx[:N_GAL])
        val_g += [(i, k) for i in idx[N_GAL:N_GAL + N_VAL]]
        test_g += [(i, k) for i in idx[N_GAL + N_VAL:N_GAL + N_VAL + MAX_TEST]]

    def pool(ids):
        out = []
        for pid in ids:
            out += list(rng.permutation(by_id[pid])[:MAX_IMP])
        return np.array(out)

    return gal, val_g, pool(val_ids), test_g, pool(test_ids)


def umbral_far(gen, imp):
    cand = np.unique(np.concatenate([gen, imp]))
    # umbral más permisivo con FAR <= objetivo (búsqueda ordenada, equivalente a la de 02_evaluar.py)
    imp_o = np.sort(imp)
    far = 1 - np.searchsorted(imp_o, cand, side="left") / len(imp_o)
    ok = np.where(far <= FAR_OBJ)[0]
    return float(cand[ok[0]]) if len(ok) else float(cand[-1]) + 1e-6


def similitudes(tipo, F, gal_idx, probe_idx, regla, aux=None):
    """Matriz (pruebas x 11 personas). 'regla': promedio | vecino."""
    P = F[probe_idx]
    if tipo == "chi2":
        refs = [F[g].mean(axis=0, keepdims=True) if regla == "promedio" else F[g] for g in gal_idx]
        S = np.zeros((len(P), len(refs)), np.float32)
        for j, R in enumerate(refs):
            d = np.stack([(((P - r) ** 2) / (P + r + 1e-10)).sum(axis=1) for r in R], axis=1)
            S[:, j] = -d.min(axis=1)
        return S
    if tipo == "euclid":                                            # distancia euclidiana (la habitual en Eigen/Fisherfaces)
        refs = [F[g].mean(axis=0, keepdims=True) if regla == "promedio" else F[g] for g in gal_idx]
        return np.stack([-np.linalg.norm(P[:, None, :] - R[None, :, :], axis=2).min(axis=1) for R in refs], axis=1)
    P = normalizar(P)
    refs = [normalizar(normalizar(F[g]).mean(axis=0, keepdims=True)) if regla == "promedio" else normalizar(F[g]) for g in gal_idx]
    return np.stack([(P @ R.T).max(axis=1) for R in refs], axis=1)


def evaluar(nombre, F, L, tipo="coseno", regla="promedio"):
    """F: matriz de características o función(gal_idx, imp_val) -> matriz (para PCA / LDA por sorteo)."""
    res, G, I = [], [], []
    for seed in range(N_SEMILLAS):
        gal, val_g, imp_val, test_g, imp_test = particion(L, seed)
        Fx = F(gal, imp_val) if callable(F) else F
        gv = similitudes(tipo, Fx, gal, [i for i, _ in val_g], regla).max(axis=1)
        iv = similitudes(tipo, Fx, gal, imp_val, regla).max(axis=1)
        thr = umbral_far(gv, iv)
        S = similitudes(tipo, Fx, gal, [i for i, _ in test_g], regla)
        verdad = np.array([k for _, k in test_g])
        gs, gp = S.max(axis=1), S.argmax(axis=1)
        its = similitudes(tipo, Fx, gal, imp_test, regla).max(axis=1)
        acc = gs >= thr
        VP = int((acc & (gp == verdad)).sum())
        FN = len(verdad) - VP
        FP = int((its >= thr).sum())
        VN = len(its) - FP
        prec = VP / (VP + FP) if VP + FP else 0.0
        rec = VP / (VP + FN)
        res.append(dict(seed=seed, umbral=thr, VP=VP, FN=FN, FP=FP, VN=VN,
                        accuracy=(VP + VN) / (VP + VN + FP + FN), precision=prec, recall=rec,
                        f1=2 * prec * rec / (prec + rec) if prec + rec else 0.0,
                        FAR=FP / (FP + VN), FRR=float((~acc).sum() / len(verdad)),
                        MIR=float((acc & (gp != verdad)).sum() / len(verdad)),
                        rank1=float((gp == verdad).mean())))
        # AUC con puntajes normalizados por sorteo respecto del umbral de cada sorteo
        G.append(gs); I.append(its)
    G, I = np.concatenate(G), np.concatenate(I)
    orden = np.sort(I)
    auc = float(np.mean((np.searchsorted(orden, G, "left") + np.searchsorted(orden, G, "right")) / 2 / len(I)))
    medias = {k: float(np.mean([r[k] for r in res])) for k in res[0] if k not in ("seed", "VP", "FN", "FP", "VN")}
    sds = {k: float(np.std([r[k] for r in res], ddof=1)) for k in medias}
    return dict(nombre=nombre, regla=regla, media=medias, sd=sds, AUC=auc, filas=res)


def main():
    t_ini = time.time()
    os.makedirs(OUT, exist_ok=True)
    z = np.load(os.path.join(OUT, "embeddings_lfw20.npz"), allow_pickle=True)
    arc, L = z["emb"], z["label"]
    decir("Preparando rostros alineados (YuNet, 112x112)...")
    crops, L2 = recortes()
    if not np.array_equal(L, L2):
        sys.exit("Las etiquetas de los recortes no coinciden con las de los vectores guardados.")
    decir(f"Rostros: {len(crops)} | personas: {len(np.unique(L))} | sorteos: {N_SEMILLAS}")
    resultados, tiempos = [], {}

    def registrar(r, ms, familia):
        r.update(ms=ms, familia=familia)
        resultados.append(r)
        m = r["media"]
        decir(f"{r['nombre']:<34} acc {m['accuracy']*100:6.2f}  F1 {m['f1']*100:6.2f}  FAR {m['FAR']*100:5.2f}  "
              f"FRR {m['FRR']*100:6.2f}  Rank-1 {m['rank1']*100:6.2f}  AUC {r['AUC']:.4f}  {ms:7.1f} ms")

    registrar(evaluar("ArcFace ResNet50 (preentrenado)", arc, L), float(z["t_emb_ms"].mean()), "profundo")

    opcionales = [("ArcFace MobileFaceNet", M + "/w600k_mbf.onnx", 1 / 127.5, (127.5, 127.5, 127.5), True),
                  ("SFace (OpenCV Zoo)", M + "/face_recognition_sface_2021dec.onnx", 1.0, (0, 0, 0), True)]
    for nombre, ruta, esc, med, swap in opcionales:
        if os.path.exists(ruta):
            F, ms = vectores_onnx(crops, ruta, esc, med, swap)
            registrar(evaluar(nombre, F, L), ms, "profundo")
        else:
            decir(f"(omitido: {nombre}; falta {os.path.basename(ruta)})")

    gray = grises(crops)
    X = gray.reshape(len(gray), -1).astype(np.float32) / 255.0

    def eigen(gal, imp_val):
        base = np.concatenate([np.concatenate(gal), imp_val])          # nunca usa imágenes de prueba
        p = PCA(n_components=150, whiten=False, svd_solver="randomized", random_state=0).fit(X[base])
        return p.transform(X).astype(np.float32)

    def fisher(gal, imp_val):
        base = np.concatenate([np.concatenate(gal), imp_val])
        g = np.concatenate(gal)
        # Belhumeur et al.: antes de LDA, PCA a N - c dimensiones (55 fotos - 11 personas = 44) para no degenerar
        p = PCA(n_components=len(g) - N_ENROLL, svd_solver="randomized", random_state=0).fit(X[base])
        y = np.concatenate([[k] * len(a) for k, a in enumerate(gal)])
        lda = LDA().fit(p.transform(X[g]), y)
        return lda.transform(p.transform(X)).astype(np.float32)

    H, ms_lbph = lbph(gray)
    for nombre, F, tipo in [("Eigenfaces (PCA)", eigen, "coseno"), ("Fisherfaces (PCA + LDA)", fisher, "coseno"), ("LBPH (LBP 8x8)", H, "chi2")]:
        distancias = [tipo] if tipo == "chi2" else ["coseno", "euclid"]
        cand = [evaluar(nombre, F, L, d, regla) for d in distancias for regla in ("promedio", "vecino")]
        for c, d in zip(cand, [d for d in distancias for _ in range(2)]):
            c["distancia"] = d
        mejor = max(cand, key=lambda r: (r["media"]["f1"], r["AUC"]))
        for c in cand:
            decir(f"   [{nombre} · {c['distancia']} · regla {c['regla']}: F1 {c['media']['f1']*100:.2f}, AUC {c['AUC']:.4f}]")
        if nombre.startswith("LBPH"):
            ms = ms_lbph
        else:
            gal, _, imp_val, _, _ = particion(L, 0)
            base = np.concatenate([np.concatenate(gal), imp_val])
            p = PCA(n_components=150 if "Eigen" in nombre else 44, svd_solver="randomized", random_state=0).fit(X[base])
            t0 = time.perf_counter()
            for i in range(300):
                p.transform(X[i:i + 1])
            ms = (time.perf_counter() - t0) * 1000 / 300
        registrar(mejor, ms, "clásico")

    json.dump([{k: v for k, v in r.items() if k != "filas"} for r in resultados],
              open(os.path.join(OUT, "benchmark.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "benchmark_por_sorteo.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["metodo", "regla"] + list(resultados[0]["filas"][0].keys()))
        for r in resultados:
            for fila in r["filas"]:
                w.writerow([r["nombre"], r["regla"]] + list(fila.values()))
    decir(f"Listo en {time.time() - t_ini:.0f} s")
    open(os.path.join(OUT, "benchmark_stdout.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
