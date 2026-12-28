# B9 · Sustentación (5 minutos) y preguntas difíciles

## Guion de 5 minutos

**1. Problema (45 s).** En la Municipalidad Distrital de Umachiri, 11 trabajadores de planilla marcan su asistencia a mano. Un sistema con reconocimiento facial puede ahorrar tiempo, pero solo sirve si acepta a quien debe y rechaza a quien no. Antes de ponerlo en la puerta hay que medir dos errores: aceptar a un desconocido (FAR) y rechazar a un inscrito (FRR). Un ejemplo: si el sistema deja entrar a un compañero que no marcó, la asistencia pierde valor; si rechaza al trabajador cada mañana, nadie lo querrá usar. La pregunta de este examen fue: con el mismo protocolo, ¿un modelo profundo preentrenado supera a los métodos clásicos, y respeta un FAR de 1 % o menos y un FRR de 5 % o menos?

**2. Método (1 min 15 s).** Como los trabajadores aún no han sido fotografiados (falta consentimiento, Ley 29733), usé 3 023 imágenes públicas de 62 personas del conjunto LFW. En 30 sorteos inscribí a 11 personas al azar, con 5 fotos de galería, 5 de validación y hasta 20 de prueba, y el resto como desconocidos. ArcFace convierte cada rostro en una lista de 512 números y decide por la similitud entre listas; YuNet solo localiza el rostro. Comparé ArcFace con YuNet (sin entrenarlo) contra tres métodos clásicos: LBPH, Eigenfaces y Fisherfaces. El umbral se calibra en validación para FAR ≤ 1 %. Elegí 30 sorteos para ver cuánto cambia el resultado según quién se inscribe. Todo se regenera con un solo comando desde los datos crudos, que tienen huella SHA-256.

**3. Resultado principal, con incertidumbre (1 min 15 s).** El F1 resume aciertos y errores en una sola cifra. ArcFace obtuvo un F1 medio de 98,3 %; los clásicos, entre 1,7 % y 17,3 %. Frente al mejor clásico (LBPH), la diferencia mediana es de 81,6 puntos, con intervalo de confianza de 95 % de 78,9 a 83,9. El FRR fue 0,98 % (0,71 a 1,27) y cumple el límite de 5 %. El FAR fue 1,69 % (0,94 a 2,53): el intervalo incluye 1 %, así que **no puedo afirmar que cumple**, y de hecho lo superó en 14 de los 30 sorteos.

**4. Limitación principal (1 min).** Los datos son de LFW, no de Umachiri, y los 30 sorteos reutilizan las mismas imágenes: los valores p son optimistas y por eso reporto intervalos y tamaños de efecto. Además cambié la regla de elección del rostro después de ver una primera corrida con más errores; lo declaré y lo medí en un análisis de sensibilidad (con la regla original el FRR sube a 1,74 %, sin cambiar las conclusiones). No evalué suplantación, es decir, engañar al sistema con una foto, ni afiné el modelo con datos locales, que era el segundo objetivo; eso queda como pendiente declarado y no lo cuento como logrado.

**5. Siguiente paso (30 s).** Primero, captar a los 11 trabajadores con consentimiento informado, repetir el mismo protocolo con un solo comando y calibrar el umbral con más imágenes de validación para que el FAR cumpla el límite en cada sorteo. Con eso sí se podrá contrastar la hipótesis sobre el modelo implementado en la entidad.

## Tres preguntas difíciles

**P1. «Su FAR es 1,69 %, mayor que el 1 % que se fijó. ¿Por qué dice entonces que el sistema es bueno?»**
No lo digo. Digo que el FRR cumple y que el FAR queda cerca del límite sin que pueda demostrar que lo cumple: su intervalo de 95 % va de 0,94 a 2,53. El FAR de la prueba supera al de validación porque el umbral se calibra con pocas imágenes. Hay margen para endurecer el umbral, ya que el FRR es 0,98 % frente a un límite de 5 %; pero eso hay que comprobarlo en la fase B, no suponerlo.

**P2. «¿Qué valor tiene un resultado con fotos de famosos si usted quiere medir a los trabajadores de Umachiri?»**
Valor de protocolo, no de predicción. Muestra que el flujo completo funciona, que el modelo supera a los clásicos con margen enorme y que los errores se concentran en imágenes con varios rostros o cajas atípicas (al excluirlas, el FRR cae a 0,02 %, aunque eso es una hipótesis y no una prueba causal). Lo que no puedo decir es que en la puerta del municipio dará las mismas cifras: la iluminación, la cámara y las personas son distintas. Por eso lo declaro como evidencia preliminar y el mismo código se repite con los datos reales.

**P3. «Los 30 sorteos salen de las mismas imágenes y usted cambió una regla tras ver el resultado. ¿Por qué debería confiar?»**
Tiene razón en ambas cosas, y ambas están declaradas. Los sorteos no son independientes, así que los valores p son optimistas: me apoyo en el tamaño del efecto (81,6 puntos), que ninguna corrección razonable revierte, y no en el p. El cambio de regla (de mayor confianza a rostro central) lo hice después de ver 25 imágenes mal elegidas; la regla original está medida en el escenario S1, con el mismo veredicto en las comparaciones. Lo que sigue sin resolver es cuánto generalizan estas cifras a personas nuevas; para eso hace falta la fase B.

---
*Nota:* el guion principal tiene unas 520 palabras, que a ritmo tranquilo toma entre 4 y 5 minutos. Los nombres de los ocho eslabones de la cadena de trazabilidad (E1–E8) de `B9_autoevaluacion_CTA.csv` son **supuestos** del autor del trabajo, porque su definición oficial está en el libro del curso, que no se tuvo a la vista; hay que reemplazarlos por los nombres del curso antes de entregar.
