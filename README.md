# Evaluación de ArcFace frente a métodos clásicos para control de asistencia (SIS233 · examen final)

**Objetivo.** Medir, con un protocolo común y reproducible, qué tan bien un modelo ArcFace preentrenado (detector YuNet + ArcFace ResNet50, CPU) reconoce a 11 personas inscritas y rechaza a desconocidos, y compararlo con LBPH, Eigenfaces y Fisherfaces. Es la **fase A** (fuera de línea, datos públicos LFW) de la tesis sobre control de asistencia en la Municipalidad Distrital de Umachiri. La fase B (11 trabajadores reales) **no está hecha**.

## Estructura
```
datos/crudos/lfw_funneled/   3 023 JPG de 62 personas, SIN modificar (huellas en evidencias/B3_hashes_crudos.txt)
datos/procesados/            tablas tidy generadas (no se versionan; se regeneran)
modelos/                     yunet.onnx (incluido) · w600k_r50.onnx (se descarga; no se incluye)
src/                         01 extraer vectores · 02 evaluar · 03 benchmark · 05 preparar y analizar · 06 figuras
herramientas/                hashes de crudos, resultados brutos con commit
evidencias/                  archivos B1–B9 del examen y MANIFIESTO.json
ejecutar_todo.py             un solo comando que regenera resultados, tablas y figuras
manifest.py                  genera/valida el manifiesto SHA-256 de la carpeta de evidencias
requirements.txt             versiones exactas
```

## Ejecutar en un entorno limpio (Python 3.12)
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python modelos\descargar_modelos.py      # baja buffalo_l.zip (~280 MB) y verifica el SHA-256 de w600k_r50.onnx
.venv\Scripts\python ejecutar_todo.py                  # ~25–40 min en CPU de 4 núcleos (incluye huellas de crudos y resultados brutos con commit)
.venv\Scripts\python -I manifest.py evidencias
```
`ejecutar_todo.py` es el **único comando** que regenera resultados (`resultados/`, `resultados_S1/`, `resultados_S2/`), tablas procesadas, `evidencias/B3_hashes_crudos.txt`, `B4_resultados_brutos.csv`, `B5_*.csv` y las figuras `B6_fig1.png` y `B6_fig2.png`. El manifiesto se genera después con `manifest.py`. Las semillas están fijas (sorteos 0–29, bootstrap 20260621).

## Datos crudos intactos
Ningún script escribe en `datos/crudos/`. Comprobación: `python herramientas/hash_crudos.py` y comparar con `evidencias/B3_hashes_crudos.txt`.

## Licencias
- Código: MIT (`LICENSE`).
- YuNet (OpenCV Zoo): MIT. ArcFace `w600k_r50.onnx` (InsightFace): solo investigación no comercial.
- LFW: licencia formal **no verificada**; uso académico, sin redistribución.

## Estado y límites (resumen honesto)
- Resultados con LFW, no con los trabajadores de Umachiri. No hay afinamiento de ArcFace (HE2) ni medición de tiempos de registro/reportes (HE1).
- La regla del rostro se cambió a «central» después de ver una primera corrida; se mide su efecto en S1.
- Los 30 sorteos remuestrean las mismas imágenes: no son independientes.
- Sin DOI propio para los datos. Código y evidencias publicados en https://github.com/JM3920/examen-sis233 (sin las fotografías).

## Sobre esta copia pública

- **No incluye las fotografías** (`datos/crudos/`, 3 023 JPG de LFW): son rostros de terceros y la licencia del conjunto no se verificó en esta evaluación. Para obtenerlas de la fuente original y comprobar sus huellas, después de instalar las dependencias y antes de `ejecutar_todo.py`:

  ```
  .venv\Scripts\python herramientas\descargar_crudos.py
  ```

- Los commits que citan las evidencias (`6ebbaf7`, `9a0cc3c`) pertenecen al historial local, que no se publica porque contiene las fotografías. Su registro está en `HISTORIAL_GIT.txt`.
- El modelo ArcFace (`w600k_r50.onnx`) tampoco se incluye: se descarga con `modelos/descargar_modelos.py`.
