# B8 · Declaración de uso de inteligencia artificial (Anexo 01)

**Herramienta:** Claude (Anthropic), usado mediante Claude Code en la aplicación de escritorio, con acceso a los archivos del proyecto y a una terminal en el equipo del estudiante.
**Fecha:** 21/12/2026 (examen) y sesiones previas del proyecto (tesis y prototipo, detalladas abajo).

## Qué hizo la IA, en el orden en que ocurrió
| Momento | Uso de la IA | Qué se verificó |
|---|---|---|
| Sesiones previas (2026) | Redactó con el estudiante el borrador de tesis, el proyecto, las diapositivas y el guion de defensa; escribió el prototipo de reconocimiento facial (Python/FastAPI) y los scripts de evaluación original (`02_evaluar`, `03_benchmark`) | Cifras contrastadas con los PDF de la bibliografía; resultados reproducidos hoy (ver abajo) |
| 21/12/2026 | Armó este repositorio: copió los scripts previos con parches (`src/comun.py`, 01, 02, 03), escribió `05_preparar_analizar.py`, `06_generar_figuras.py`, `manifest.py`, `ejecutar_todo.py` | Los vectores re-extraídos son idénticos a los previos (diferencia 0,0); VP/FN/FP/VN coinciden con el informe anterior |
| 21/12/2026 | Buscó y verificó referencias (API de Crossref y OpenAlex, capturas con Edge sin interfaz y con el navegador integrado) | DOI comprobado uno por uno; se encontró y corrigió un DOI erróneo de YuNet; las cifras citadas se buscaron en los PDF |
| 21/12/2026 | Redactó los archivos B1–B9 con los números que salieron de los scripts | Cada cifra de los textos se toma de `B5_resultados.csv`, `B5_sensibilidad.csv` o los resultados brutos |
| 21/12/2026 | Intentó consultar el sitio de MDPI simulando un navegador; el sistema lo bloqueó y **no se repitió** | — |

## Qué NO hizo la IA
- No inventó datos ni resultados: todo número sale de un script del repositorio o de un PDF/página citada.
- No tuvo acceso a Scopus, Web of Science, ACM ni a las bases de la universidad; esas búsquedas **no se hicieron**.
- No recolectó datos de los trabajadores de Umachiri (no existen todavía).

## Qué debe confirmar el estudiante (no lo puede afirmar la IA)
- [completar] Qué partes leyó y entendió personalmente, y cuáles revisó antes de entregar.
- [completar] Si ejecutó él mismo `python ejecutar_todo.py` y obtuvo las mismas cifras.
- [completar] Si abrió por su cuenta al menos tres de las referencias de `B1_verificacion.png`.
- [completar] Firma y fecha. La declaración de integridad del examen dice que los archivos los produjo el estudiante durante el examen; aquí la IA los produjo bajo su dirección y **debe decirse tal cual** en la declaración de integridad.

## Responsabilidad
El estudiante responde por el contenido. Los errores que se detectaron durante el trabajo se documentan en las secciones de limitaciones (por ejemplo, el cambio de regla de rostro tras ver el primer resultado y el DOI de YuNet).
