# B2 · Validez y confiabilidad (control experimental del artefacto)

El «instrumento» de este trabajo es un artefacto de software (detector YuNet + ArcFace + regla de decisión). No hay cuestionario; se controla así:

## Validez
- **De constructo:** «reconocer a un trabajador» se operacionaliza como aceptar a un inscrito con su identidad correcta (VP), rechazar a un impostor (VN) y no confundir identidades (MIR). Las métricas usan las definiciones estándar (FAR = FP/(FP+VN), FRR = FN/(FN+VP)), las mismas que define Surantha y Sugijakko (2024).
- **De contenido:** se reportan tanto errores de aceptación (seguridad) como de rechazo (comodidad) y la identificación errónea; no solo exactitud.
- **De criterio:** las cifras del artefacto se contrastan con una línea base clásica (LBPH, Eigenfaces, Fisherfaces) bajo el mismo protocolo, no con valores de otros estudios.
- **Ecológica (limitación):** los datos son LFW (público, imágenes de prensa), no fotos de los 11 trabajadores en la puerta del municipio. La validez externa hacia Umachiri queda **pendiente** de la fase B.

## Confiabilidad (repetibilidad)
- **Determinista:** modelos preentrenados fijos (hash SHA-256 verificado), sin entrenamiento, CPU, versiones fijadas en `requirements.txt`. Los vectores re-extraídos son idénticos bit a bit a los de la corrida previa (diferencia máxima 0,0; comprobado el 21/12/2026).
- **Aleatoriedad controlada:** 30 sorteos con semillas 0–29 (quién se inscribe, qué fotos van a galería/validación/prueba); el bootstrap del análisis usa la semilla 20260621.
- **Estabilidad:** la variación entre sorteos se reporta (media, desviación e IC bootstrap). Los 30 sorteos remuestrean las mismas 3 023 imágenes, así que **no son independientes**: las dispersiones subestiman la incertidumbre frente a un conjunto de personas nuevo.
- **Medición de tiempos:** se miden en una sola máquina (CPU, Windows 11); no se promedian varias máquinas, y los atípicos de tiempo (M5) se marcan sin borrarse.
- **Prueba cruzada de implementación:** la evaluación y el benchmark se repiten en un clon limpio del repositorio (ver `B4_ejecucion_limpia.md`) y se comparan con la corrida de desarrollo.

**Diferencias de segundo decimal entre tablas.** Los intervalos bootstrap de `B5_resultados.csv` y de `B5_sensibilidad.csv` se calculan con la misma semilla pero con secuencias de remuestreo distintas, de modo que el mismo intervalo puede diferir en el segundo decimal (por ejemplo, el límite superior del FRR es 1,27 en una tabla y 1,28 en la otra). No cambia ninguna conclusión.

## Amenaza conocida a la confiabilidad
La carga de imágenes replica el comportamiento de scikit-learn (conversión a float32/255 y vuelta a uint8 por truncamiento), que puede cambiar un nivel de gris en algunos píxeles. Se replicó adrede para que los resultados coincidan con los informes previos; está documentado en `src/comun.py`.
