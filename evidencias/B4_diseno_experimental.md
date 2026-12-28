# B4 · Diseño experimental (fase A: experimento fuera de línea)

## Hipótesis
Las hipótesis específicas HE1 y HE2 del proyecto **no se pueden contrastar aquí**: HE1 (tiempos de registro y reportes, fase B) necesita a los 11 trabajadores; HE2 (afinamiento de ArcFace) exige un modelo afinado que **no existe** (solo se usó el modelo preentrenado y se calibró el umbral). Lo que sí se contrasta:

- **HC (comparación; se agregó para este examen a partir del benchmark de la tesis):** el modelo ArcFace preentrenado supera a LBPH, Eigenfaces y Fisherfaces en F1 y Rank-1 bajo el mismo protocolo. H0: la diferencia mediana por sorteo es 0 (prueba de Wilcoxon de rangos con signo, bilateral, corrección de Holm por 6 comparaciones).
- **HE3 (del proyecto):** con usuarios inscritos e impostores, FAR ≤ 1 % y FRR ≤ 5 %. Se contrasta cada una con una prueba unilateral sobre los 30 sorteos (H0 FAR ≤ 1 % contra FAR > 1 %; H0 FRR ≥ 5 % contra FRR < 5 %) y con el intervalo de Clopper–Pearson sobre los intentos agrupados. **Aviso:** HE3 se refiere al modelo en la entidad; con LFW es solo evidencia preliminar.

## Variables
| Rol | Variable | Valores / unidad |
|---|---|---|
| Independiente | método de reconocimiento | ArcFace (preentrenado), LBPH, Eigenfaces, Fisherfaces |
| Dependientes | F1, Rank-1, FAR, FRR, MIR (identificación errónea), AUC | proporciones 0–1 (se muestran en %) |
| Dependiente secundaria | tiempo por imagen en CPU | milisegundos |
| Controladas | conjunto de imágenes (62 personas, 3 023), tamaño de alineación (112 × 112), 11 inscritos, 5 fotos de galería, 5 de validación, ≤ 20 de prueba, impostores = las otras 51 personas repartidas por mitades entre validación y prueba (hasta 10 imágenes por persona), calibración del umbral (FAR ≤ 1 % en validación), regla del rostro (central) | fijas |
| De ruido | quién se inscribe y qué fotos van a cada partición | aleatorio, semilla del sorteo |

## Condiciones, repeticiones y por qué
- **Condiciones:** 4 métodos × los mismos 30 sorteos (diseño pareado: cada sorteo evalúa los 4 métodos con las mismas personas y fotos).
- **Repeticiones:** 30 sorteos (semillas 0–29). Razón: es la convención mínima para describir una distribución de resultados y permite una prueba de Wilcoxon con resolución suficiente (con 30 pares el menor p bilateral posible es ≈ 2·10⁻⁹); cada sorteo cuesta segundos una vez extraídos los vectores. **Límite honesto:** los 30 sorteos remuestrean las mismas 62 personas y 3 023 imágenes, así que no son 30 estudios independientes; más sorteos no darían información sobre personas nuevas. La incertidumbre real depende de las 62 identidades.
- **Escenarios de sensibilidad:** BASE (regla del rostro central), S1 (regla de mayor confianza del detector) y S2 (excluir las imágenes con marcas de calidad M1–M4); ver `B5_sensibilidad.csv`.
- **Sesgo a favor de los clásicos (deliberado):** para cada método clásico se prueban 4 variantes (distancia coseno o euclídea × regla promedio o vecino) y se informa la de mayor F1 media **en prueba**, lo que los favorece. Si ArcFace gana igual, la conclusión es conservadora.

## Amenazas a la validez (≥ 4)
1. **Interna – decisión posterior al primer resultado.** La primera corrida eligió el rostro de mayor confianza y falló en 25 imágenes con varios rostros; se cambió a «rostro central» **después de ver ese resultado**. Es una decisión *post hoc*. Mitigación: se declara, se mide en S1 (regla original) y se reporta si cambia la conclusión.
2. **Interna – fuga entre calibración y prueba.** Si el umbral se calibrara con las mismas imágenes de prueba, el FAR/FRR saldría optimista. Mitigación: umbral calibrado solo con validación y con identidades impostoras distintas a las de prueba.
3. **Externa – LFW no es Umachiri.** LFW son fotos de prensa de personas conocidas, mayoritariamente de adultos y con muchas fotos por persona; los trabajadores serán captados con cámara web en una puerta, con luz variable. Las cifras no se pueden trasladar a la entidad; falta la fase B.
4. **Externa – selección de las 62 personas.** Solo entran personas con ≥ 20 fotos, que suelen ser figuras públicas muy fotografiadas; no representan a una población general.
5. **De constructo – «impostor» = desconocido de LFW.** No hay intentos de suplantación (foto, video, máscara) ni personas que intentan engañar; el FAR mide aceptar a un desconocido normal, no a un atacante (Surantha y Sugijakko, 2024, miden suplantación).
6. **De constructo – prevalencia.** Precisión y F1 dependen de la proporción de impostores (7 800 contra 5 520 intentos reales), fijada por el diseño; FAR y FRR no dependen de ella. Se reportan ambas familias.
7. **De conclusión – independencia y comparaciones múltiples.** Los sorteos no son independientes (p optimistas) y se hacen 6 comparaciones: se aplica Holm y se destacan tamaños del efecto e intervalos, no solo p.
8. **De conclusión – FAR cerca del límite.** El FAR medio (≈ 1,7 %) y el objetivo (1 %) difieren por poco y la calibración tiene ruido; con un solo conjunto no se puede decir si un umbral más estricto cumpliría ambos límites.
