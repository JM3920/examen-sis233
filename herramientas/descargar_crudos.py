# -*- coding: utf-8 -*-
"""Descarga LFW (funneled) con scikit-learn y copia solo los archivos listados en
evidencias/B3_hashes_crudos.txt, comprobando el SHA-256 de cada uno.

Uso:  python herramientas/descargar_crudos.py [carpeta_de_cache]
"""
import hashlib, os, re, shutil, sys
from sklearn.datasets import fetch_lfw_people

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cache = sys.argv[1] if len(sys.argv) > 1 else None

lista = []
with open(os.path.join(RAIZ, "evidencias", "B3_hashes_crudos.txt"), encoding="utf-8") as f:
    for linea in f:
        m = re.match(r"([0-9a-f]{64})\s+\*?(datos/crudos/lfw_funneled/\S.*?)\s*$", linea)
        if m:
            lista.append(m.groups())
if not lista:
    sys.exit("No se pudo leer la lista de huellas.")

datos = fetch_lfw_people(data_home=cache, funneled=True, min_faces_per_person=20, download_if_missing=True)
del datos
from sklearn.datasets import get_data_home
origen = os.path.join(get_data_home(cache), "lfw_home", "lfw_funneled")

malas = 0
for huella, ruta in lista:
    destino = os.path.join(RAIZ, *ruta.split("/"))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    shutil.copyfile(os.path.join(origen, *ruta.split("/")[-2:]), destino)
    with open(destino, "rb") as f:
        malas += hashlib.sha256(f.read()).hexdigest() != huella
print(f"{len(lista)} archivos copiados | huellas que no coinciden: {malas}")
sys.exit(1 if malas else 0)
