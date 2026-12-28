# -*- coding: utf-8 -*-
"""Descarga el modelo ArcFace (w600k_r50.onnx, dentro de buffalo_l.zip de InsightFace v0.7) y verifica su SHA-256.
Uso: python modelos/descargar_modelos.py   (no se versiona por tamaño y por su licencia de uso solo en investigación)"""
import hashlib, os, sys, urllib.request, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__))
URL = "https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip"
SHA = {"w600k_r50.onnx": "4c06341c33c2ca1f86781dab0e829f88ad5b64be9fba56e56bc9ebdefc619e43",
       "yunet.onnx": "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

dest = os.path.join(AQUI, "w600k_r50.onnx")
if not os.path.exists(dest):
    z = os.path.join(AQUI, "buffalo_l.zip")
    print("descargando", URL); urllib.request.urlretrieve(URL, z)
    with zipfile.ZipFile(z) as zf:
        with zf.open("w600k_r50.onnx") as src, open(dest, "wb") as out:
            out.write(src.read())
    os.remove(z)
for n, esperado in SHA.items():
    real = sha(os.path.join(AQUI, n))
    print(("OK    " if real == esperado else "DISTINTO"), n, real)
    if real != esperado:
        sys.exit(1)
