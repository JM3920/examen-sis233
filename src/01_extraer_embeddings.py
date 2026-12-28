# -*- coding: utf-8 -*-
"""
Paso 1 - Detección, alineación y embeddings ArcFace (CPU).
Pipeline: YuNet (detector, 5 puntos) -> alineación 112x112 -> ArcFace ResNet50 (ONNX, w600k_r50).
Entrada : datos/crudos/lfw_funneled/<persona>/*.jpg   (solo lectura)
Salida  : resultados/embeddings_lfw20.npz y resultados/extraccion_log.csv (una fila por imagen)
Variable de entorno REGLA_ROSTRO = central (por defecto) | maxconf  (decisión de depuración, ver B5)
"""
import os, time, csv
import numpy as np
import cv2
from comun import RES, MODELOS, REGLA, detector, listar, leer_bgr, elegir, alinear

os.makedirs(RES, exist_ok=True)
det = detector()
net = cv2.dnn.readNetFromONNX(os.path.join(MODELOS, "w600k_r50.onnx"))


def embed(face112):
    blob = cv2.dnn.blobFromImage(face112, 1.0 / 127.5, (112, 112), (127.5, 127.5, 127.5), swapRB=True)
    net.setInput(blob)
    e = net.forward().flatten().astype(np.float32)
    return e / np.linalg.norm(e)


def main():
    items = listar()
    names = sorted({p for p, _, _ in items})  # índice = orden alfabético, como np.unique
    labels_all = [names.index(p) for p, _, _ in items]
    print("imágenes:", len(items), "| personas:", len(names), "| regla de rostro:", REGLA, flush=True)
    E, L, BRIGHT, T_DET, T_EMB, rows = [], [], [], [], [], []
    for i, (persona, archivo, ruta) in enumerate(items):
        bgr = leer_bgr(ruta)
        t0 = time.perf_counter()
        det.setInputSize((bgr.shape[1], bgr.shape[0]))
        _, faces = det.detect(bgr)
        t1 = time.perf_counter()
        if faces is None or len(faces) == 0:
            rows.append((i, archivo, persona, "sin_rostro", 0, "", "", "", "", "", "", ""))
            continue
        f = elegir(faces, bgr.shape)
        f_max = faces[int(np.argmax(faces[:, 14]))]
        crop = alinear(bgr, f[4:14].reshape(5, 2))
        e = embed(crop)
        t2 = time.perf_counter()
        brillo = float(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).mean())
        E.append(e); L.append(labels_all[i]); BRIGHT.append(brillo)
        T_DET.append((t1 - t0) * 1000); T_EMB.append((t2 - t1) * 1000)
        rows.append((i, archivo, persona, "ok", len(faces), f"{f[14]:.4f}", f"{f[2]:.1f}", f"{f[3]:.1f}",
                     int(np.array_equal(f, f_max)), f"{brillo:.2f}", f"{(t1-t0)*1000:.1f}", f"{(t2-t1)*1000:.1f}"))
        if (i + 1) % 500 == 0:
            print(f"  {i+1}/{len(items)}  (detección media {np.mean(T_DET):.0f} ms, embedding medio {np.mean(T_EMB):.0f} ms)", flush=True)
    np.savez(os.path.join(RES, "embeddings_lfw20.npz"), emb=np.array(E), label=np.array(L), names=np.array(names),
             brillo=np.array(BRIGHT), t_det_ms=np.array(T_DET), t_emb_ms=np.array(T_EMB))
    with open(os.path.join(RES, "extraccion_log.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["idx", "archivo", "persona", "estado", "n_caras", "score_deteccion", "caja_ancho_px", "caja_alto_px",
                    "elegida_es_maxconf", "brillo_recorte", "t_deteccion_ms", "t_embedding_ms"])
        w.writerows(rows)
    print(f"OK: {len(E)} embeddings de {len(items)} imágenes ({len(items)-len(E)} sin rostro detectado)")
    print(f"Tiempo medio CPU: detección {np.mean(T_DET):.1f} ms + embedding {np.mean(T_EMB):.1f} ms por imagen")


if __name__ == "__main__":
    main()
