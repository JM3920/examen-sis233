# B4 · Ejecución limpia (clon nuevo, entorno nuevo)

**Fecha:** 21/12/2026, 01:20:48 a ~01:45 (hora de Lima, 24 min de cómputo). **Equipo:** Intel Core i5-10210U (8 hilos), 7,8 GB de RAM, Windows 11, solo CPU.
**Commit ejecutado:** `6ebbaf72cd2f10d9ace947af8e0e2bd26ecce5a6` (el mismo valor está en la columna `commit` de `B4_resultados_brutos.csv`).

## Qué se hizo, en orden
1. `git clone` del repositorio a una carpeta nueva y vacía (`limpio/repo_clon`).
2. Entorno nuevo: `uv venv --python 3.12 .venv` (CPython 3.12.15) y `uv pip install -r requirements.txt`. Quedó con las 8 librerías fijadas y sus dependencias indirectas (lista completa en `B4_pip_freeze.txt`; las dependencias indirectas NO están fijadas en `requirements.txt`).
3. Modelo ArcFace: **se copió** `w600k_r50.onnx` desde la carpeta de desarrollo (ya descargado en una sesión anterior) y se ejecutó `modelos/descargar_modelos.py`, que al encontrar el archivo solo **verifica el SHA-256**: coincide (`4c06341c…c43`), igual que `yunet.onnx` (`8f2383e4…fa4`). **No se volvió a descargar el archivo (≈280 MB)**, así que la ruta de descarga de ese script no se probó en esta ejecución.
4. `python ejecutar_todo.py` (un solo comando; semillas fijas: sorteos 0–29, bootstrap 20260621). Registro completo en `B4_ejecucion.log`.

| Paso | Duración |
|---|---|
| 01 extraer vectores (principal) | 380 s |
| 02 evaluar | 5 s |
| 03 benchmark | 357 s |
| 05 preparar | 7 s |
| S1 · 01 / 02 / 03 (regla de mayor confianza) | 358 / 6 / 311 s |
| S2 · 02 (sin imágenes marcadas) | 6 s |
| 05 analizar | 14 s |
| 06 figuras | 5 s |

## Qué falló y cómo se resolvió (todo antes de la ejecución limpia, durante el desarrollo)
| Problema | Resolución |
|---|---|
| Los vectores re-extraídos diferían de los originales (diferencia máxima 0,29) | La carga del dataset original venía de scikit-learn, que **baraja** las imágenes con `RandomState(42)`; el nuevo código las leía en orden alfabético y los sorteos cambiaban. Se replicó el barajado en `src/comun.py`; tras eso la diferencia máxima fue **0,0** |
| `UnicodeEncodeError` al imprimir «−» en la consola de Windows (`05_preparar_analizar.py analizar`) | Se fuerza UTF-8 en la salida estándar de los scripts 05 y 06 |
| El código aplicaba Holm sobre 3 comparaciones por métrica, pero el diseño declara 6 | Se alineó el código con el diseño (Holm sobre las 6) |
| El texto «cumple FAR 1 %» daba «no» cuando el IC llegaba a 1 %, lo que podía leerse como «incumple» | Se cambió a «demostrado» / «no demostrado» |
| Rutas `/c/...` frente a `C:/...` entre Git Bash y Python de Windows | Se usaron rutas relativas en el repositorio |
| **En la ejecución limpia** | **No falló ningún paso.** |

## Comparación con la corrida de desarrollo
Se compararon las huellas SHA-256 de los resultados del clon limpio y los del desarrollo: `resultados_por_sorteo.csv` (principal, S1 y S2), `benchmark_por_sorteo.csv`, `log_intentos_todos.csv`, `intentos_tidy.csv`, `B5_resultados.csv` y `B5_sensibilidad.csv` son **idénticos byte a byte**. Solo difieren las columnas de tiempo de cómputo (`t_deteccion_ms`, `t_embedding_ms`, `t_total_ms`) y la marca `m_tiempo_atipico` derivada de ellas, que dependen de la carga de la máquina (tiempo medio por imagen: 91,9 ms en el informe previo, 106 ms en el desarrollo, 111 ms en el clon limpio). Las 3 023 huellas de `datos/crudos/` (`B3_hashes_crudos.txt`) coinciden con las del origen en `C:\ml\data\lfw_home` (0 diferencias) y se calcularon **después** de la ejecución, de modo que los scripts no alteraron los crudos.

## Corrección posterior (23/12/2026)
Al revisar el entregable se vio que `B6_trazabilidad.csv` decía «pendiente» en la columna de huellas del crudo: `ejecutar_todo.py` generaba las figuras **antes** de calcular las huellas. Se cambió el orden en `ejecutar_todo.py` y se volvió a ejecutar **solo** `src/06_generar_figuras.py` para regenerar las figuras y la tabla. No se repitió la ejecución completa; los resultados de `B4_resultados_brutos.csv` siguen siendo los del commit `6ebbaf7`.

## Lo que esta ejecución NO prueba
- Se hizo en el mismo equipo y con la caché de paquetes de `uv` ya llena; no demuestra que funcione en otra máquina o sin internet.
- La descarga del modelo no se probó (ver punto 3).
- El mismo código con otra versión de las dependencias indirectas podría dar resultados distintos.
