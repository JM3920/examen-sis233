# B1 · Bitácora de búsqueda

**Pregunta:** ¿qué evidencia hay sobre reconocimiento facial con aprendizaje profundo para control de asistencia, y cómo se compara con métodos clásicos bajo un protocolo común?
**Criterios:** artículos de revista o congreso con DOI; 2020 en adelante para sistemas de asistencia (los métodos fundacionales pueden ser anteriores); excluidas tesis, repositorios sin revisión y blogs.

## Búsquedas ejecutadas

| # | Fecha | Base | Ecuación | Filtros | Resultados | Observación |
|---|---|---|---|---|---|---|
| 1 | 21/12/2026 00:45 | OpenAlex (API) | `"face recognition" "deep learning" "attendance system"` | desde 2021, tipo artículo | 2 318 | La ecuación se pasa al parámetro `search`, que no interpreta operadores booleanos estrictos |
| 2 | 21/12/2026 00:45 | OpenAlex (API) | `("face recognition" OR "facial recognition") AND ("deep learning") AND ("attendance system" OR "attendance management")` | desde 2021, tipo artículo | 2 681 | Mismo aviso: lo booleano es aproximado |
| 3 | 21/12/2026 00:45 | Crossref (API) | `face recognition deep learning attendance system` | desde 2021, artículo de revista | 2 068 139 | Búsqueda difusa, no selectiva; solo se usó para verificar metadatos y descubrir candidatos |
| 4 | 14/09/2026 (heredada de la práctica de la Semana 3, no repetida hoy) | IEEE Xplore | `"face recognition" AND "deep learning" AND "attendance system"` | — | 206 | Tomada de la bitácora previa |
| 5 | 14/09/2026 (heredada) | SciELO | cadena en español | — | 0 | Tomada de la bitácora previa |

Los resultados exactos de las búsquedas 1–3 (URL, conteo y primeros cinco resultados) están en `b1_busquedas_hoy.json` (esta misma carpeta); se pueden repetir con las URL de la tabla del JSON (los conteos cambian con el tiempo).

## Cómo se llegó a las 12 fuentes de la matriz
1. Las 12 salen del corpus de 40 PDF que el proyecto ya había reunido, filtrado a las que son artículos con DOI revisados por pares. Las tesis (Chavez, Phuño, Olivos, Mamani, Gutiérrez, Velásquez) se excluyeron de la matriz por no tener revisión por pares.
2. Cada DOI se comprobó contra la API de Crossref el 21/12/2026 (título, año, revista). Resultado en `b1_crossref.json` (esta misma carpeta; la entrada Wu2023 registra el 404 del DOI viejo).
3. Cada cifra citada en `B1_estado_del_arte.md` se buscó en el PDF del corpus; tres se comprobaron además en vivo (ver `B1_verificacion.png`).
4. Se corrigió un error del borrador de tesis: el DOI de YuNet (10.1007/s11633-023-0426-7) devolvía 404; el correcto es 10.1007/s11633-023-1423-y.

## Pendientes y limitaciones (declaradas)
- **Scopus, Web of Science y ACM Digital Library no se consultaron**: requieren acceso institucional de la UNAP que no está disponible en esta sesión. Cualquier conclusión de ausencia («ningún estudio…») vale solo para las fuentes leídas, no para toda la literatura.
- Las ecuaciones 1–2 usan OpenAlex, que no aplica booleanos estrictos; no son comparables con las de IEEE.
- A10–A12 (Ahonen, Belhumeur, Wu) se verificaron solo en metadatos; no se leyeron.
- Varias referencias del borrador de tesis no tienen DOI (tesis, libros, software, repositorios); no cuentan para el mínimo de la matriz.
