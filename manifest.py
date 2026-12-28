# -*- coding: utf-8 -*-
"""Manifiesto de la carpeta de evidencias: SHA-256, tamaño y fecha de cada archivo, y verificación de los nombres exigidos.
Uso:  python -I manifest.py evidencias   ->  evidencias/MANIFIESTO.json"""
import datetime, hashlib, json, os, subprocess, sys

ESPERADOS = {
    1: ["B1_matriz_antecedentes.csv", "B1_bitacora_busqueda.md", "B1_estado_del_arte.md", "B1_verificacion.png"],
    2: ["B2_diccionario_datos.csv", "B2_validez_confiabilidad.md", "B2_ficha_FAIR.md"],
    3: ["B3_hashes_crudos.txt", "B3_ficha_recoleccion.md", "B3_plan_proteccion_datos.md"],
    4: ["B4_ejecucion_limpia.md", "B4_diseno_experimental.md", "B4_resultados_brutos.csv"],
    5: ["B5_preparar_analizar.py", "B5_datos_procesados.csv", "B5_bitacora.csv", "B5_resultados.csv", "B5_sensibilidad.csv"],
    6: ["B6_fig1.png", "B6_fig2.png", "B6_generar_figuras.py", "B6_interpretacion.md", "B6_trazabilidad.csv"],
    7: ["B7_matriz_objetivo_hallazgo.csv", "B7_discusion_conclusiones.md"],
    8: ["B8_resumen_abstract.md", "B8_revista_objetivo.md", "B8_metodos.md", "B8_declaracion_IA.md"],
    9: ["B9_autoevaluacion_CTA.csv", "B9_sustentacion.md"],
}


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit("Uso: python -I manifest.py <carpeta_de_evidencias>")
    carpeta = sys.argv[1]
    archivos = []
    for d, _, fs in os.walk(carpeta):
        for f in sorted(fs):
            if f == "MANIFIESTO.json":
                continue
            r = os.path.join(d, f)
            st = os.stat(r)
            archivos.append(dict(archivo=os.path.relpath(r, carpeta).replace("\\", "/"), bytes=st.st_size, sha256=sha256(r),
                                 modificado=datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")))
    presentes = {a["archivo"] for a in archivos}
    faltan = {f"B{b}": [n for n in ns if n not in presentes] for b, ns in ESPERADOS.items()}
    faltan = {k: v for k, v in faltan.items() if v}
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        commit = ""
    m = dict(generado=datetime.datetime.now().isoformat(timespec="seconds"), carpeta=carpeta, commit=commit, n_archivos=len(archivos),
             faltantes_por_bloque=faltan, valido=not faltan, archivos=archivos)
    with open(os.path.join(carpeta, "MANIFIESTO.json"), "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)
    print(f"{len(archivos)} archivos | commit {commit[:10] or '(sin git)'} | faltantes: {faltan or 'ninguno'}")
    return 0 if not faltan else 1


if __name__ == "__main__":
    sys.exit(main())
