# B3 · Plan de protección de datos

## Qué datos hay y qué riesgo tienen
- **En este entregable:** fotos de 62 personas públicas de LFW (imágenes de prensa). Son datos biométricos de terceros que ya son públicos, pero **no se redistribuyen** fuera del curso ni se usan para nada distinto a evaluar el reconocimiento.
- **En la fase B del proyecto (pendiente):** fotos de rostro de 11 trabajadores del municipio. Un rostro es un dato biométrico, es decir, un dato sensible bajo la Ley N.º 29733 (Ley de Protección de Datos Personales, Perú).

## Reglas para los datos de los trabajadores (fase B)
1. **Consentimiento informado, libre y por escrito**, con la finalidad (control de asistencia), el plazo de conservación y cómo retirarse; se archiva firmado y separado de las imágenes.
2. **Minimización:** solo las imágenes necesarias (60 por persona, valor propuesto) y el vector de 512 números; no se guarda video continuo.
3. **Seudonimización:** en los archivos de análisis cada persona figura como U01–U11; la tabla que vincula código con nombre se guarda aparte, cifrada y con acceso solo del investigador y el asesor.
4. **Almacenamiento:** equipo local del investigador, disco cifrado; sin subir imágenes a nubes públicas ni a repositorios (`.gitignore` excluye la carpeta de datos reales).
5. **Acceso:** solo el investigador y el asesor; el municipio recibe resultados agregados, no imágenes.
6. **Conservación y eliminación:** se borran las imágenes y vectores al terminar la investigación o al retirarse una persona; se deja constancia.
7. **Registro:** el banco de datos personales se declara ante la Autoridad Nacional de Protección de Datos Personales si el municipio opera el sistema (a confirmar con su área legal).
8. **Sesgo e impacto:** se reportan errores por persona y por iluminación; ninguna decisión disciplinaria debe depender solo del sistema (siempre hay marcación alternativa).

## Estado
Estas reglas están **diseñadas, no aplicadas**: aún no hay datos de trabajadores ni formato de consentimiento firmado. Lo anterior es un plan, no una evidencia de cumplimiento.
