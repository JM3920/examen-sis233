# B2 · Ficha FAIR del conjunto de datos (Wilkinson et al., 2016)

| Campo | Valor |
|---|---|
| **Título** | Resultados de evaluación de reconocimiento facial ArcFace vs. métodos clásicos sobre LFW (62 personas, 3 023 imágenes) |
| **Qué se publica** | (a) datos crudos sin modificar `datos/crudos/lfw_funneled/` (62 carpetas, 3 023 JPG); (b) tablas procesadas en formato tidy; (c) resultados por sorteo |
| **Identificador** | **Pendiente.** No tiene DOI propio: no se ha depositado en Zenodo/OSF. Identificador provisional = hash de commit de Git (`B4_resultados_brutos.csv`) + `B3_hashes_crudos.txt`. Para ser F1 (identificador persistente) hace falta depositarlo. |
| **Licencia del código** | MIT (`LICENSE`) |
| **Licencia de los datos crudos** | **No verificada en esta evaluación.** No se comprobó una licencia formal de LFW (Huang et al., 2007); se usa solo con fines académicos y no se redistribuye fuera del curso. Pendiente: leer los términos en la página oficial de LFW antes de publicar. |
| **Licencia de los modelos** | YuNet (OpenCV Zoo): MIT. ArcFace `w600k_r50.onnx` (InsightFace, paquete buffalo_l): solo investigación no comercial; **no se incluye en el .zip**, se descarga con `modelos/descargar_modelos.py` y se verifica su SHA-256. |
| **Formato abierto** | CSV UTF-8, JSON, NPZ (NumPy), JPG; sin formatos propietarios |
| **Procedencia** | LFW funneled, descargado vía scikit-learn y copiado sin cambios; extracción y evaluación con `src/01…03`; preparación con `src/05` (ver `B5_bitacora.csv`) |
| **Versión** | commit de Git consignado en `B4_resultados_brutos.csv`; librerías fijadas en `requirements.txt` |
| **Metadatos** | `B2_diccionario_datos.csv` describe cada variable; `README.md` describe la estructura |
| **Accesibilidad** | Código y evidencias publicados en https://github.com/JM3920/examen-sis233 (sin las fotografías); entrega completa en .zip |

## Valoración FAIR
- **Findable:** parcial (sin DOI; metadatos en el README y el diccionario).
- **Accessible:** parcial (repositorio público en GitHub, sin las fotografías ni DOI; las licencias están declaradas; el modelo requiere descarga aparte).
- **Interoperable:** sí (formatos abiertos, columnas con nombre y unidad).
- **Reusable:** parcial (procedencia y versión sí; licencia de LFW ambigua; los 11 trabajadores reales **no** están en este conjunto, por la Ley 29733).
