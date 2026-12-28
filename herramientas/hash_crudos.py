# -*- coding: utf-8 -*-
"""Calcula el SHA-256 de cada archivo de datos/crudos/ y lo escribe en evidencias/B3_hashes_crudos.txt (formato sha256sum)."""
import hashlib, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = os.path.join(RAIZ, "datos", "crudos")
filas = []
for d, _, fs in os.walk(base):
    for f in fs:
        p = os.path.join(d, f)
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        filas.append((os.path.relpath(p, RAIZ).replace("\\", "/"), h.hexdigest()))
filas.sort()
os.makedirs(os.path.join(RAIZ, "evidencias"), exist_ok=True)
with open(os.path.join(RAIZ, "evidencias", "B3_hashes_crudos.txt"), "w", encoding="utf-8", newline="\n") as o:
    o.write(f"# SHA-256 de cada archivo de datos/crudos/ ({len(filas)} archivos)\n")
    for r, h in filas:
        o.write(f"{h}  {r}\n")
print(len(filas), "archivos con huella")
