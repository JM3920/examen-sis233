# -*- coding: utf-8 -*-
"""Rutas, carga de imágenes crudas y selección de rostro, comunes a todos los scripts."""
import os
import cv2
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRUDOS = os.environ.get("DATOS_CRUDOS", os.path.join(RAIZ, "datos", "crudos", "lfw_funneled"))
PROC = os.environ.get("PROCESADOS", os.path.join(RAIZ, "datos", "procesados"))
MODELOS = os.environ.get("MODELOS", os.path.join(RAIZ, "modelos"))
RES = os.environ.get("RESULTADOS", os.path.join(RAIZ, "resultados"))
REGLA = os.environ.get("REGLA_ROSTRO", "central")      # central (por defecto) | maxconf (corrida inicial)

# Plantilla estándar de 5 puntos para recortes ArcFace de 112x112 (insightface)
ARC_TEMPLATE = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                         [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float32)


def detector():
    return cv2.FaceDetectorYN.create(os.path.join(MODELOS, "yunet.onnx"), "", (320, 320),
                                     score_threshold=0.6, nms_threshold=0.3, top_k=5)


def listar():
    """[(persona, archivo, ruta)] en el mismo orden que devuelve scikit-learn (alfabético y luego barajado con semilla 42)."""
    out = []
    for p in sorted(os.listdir(CRUDOS)):
        d = os.path.join(CRUDOS, p)
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.lower().endswith(".jpg"):
                    out.append((p.replace("_", " "), f, os.path.join(d, f)))
    # scikit-learn baraja las imágenes con RandomState(42); se replica para que los sorteos sean idénticos a los ya reportados
    orden = np.arange(len(out))
    np.random.RandomState(42).shuffle(orden)
    return [out[i] for i in orden]


def leer_bgr(ruta):
    """Replica exacta de la carga previa (scikit-learn: float32 /255, luego *255 y uint8) para que
    los resultados coincidan con los ya reportados. Devuelve BGR uint8 de 250x250."""
    with Image.open(ruta) as im:
        a = np.asarray(im.crop((0, 0, 250, 250)), dtype=np.float32)
    a /= 255.0
    a = a * 255.0
    return cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2BGR)


def elegir(faces, shape, regla=None):
    """Elige un rostro entre los detectados. central: el más cercano al centro; maxconf: el de mayor puntaje."""
    regla = regla or REGLA
    if regla == "maxconf":
        return faces[int(np.argmax(faces[:, 14]))]
    cen = np.array([shape[1] / 2, shape[0] / 2])
    return faces[int(np.argmin(np.hypot(faces[:, 0] + faces[:, 2] / 2 - cen[0], faces[:, 1] + faces[:, 3] / 2 - cen[1])))]


def alinear(bgr, lm5):
    mat, _ = cv2.estimateAffinePartial2D(lm5.astype(np.float32), ARC_TEMPLATE, method=cv2.LMEDS)
    return cv2.warpAffine(bgr, mat, (112, 112), borderValue=0)
