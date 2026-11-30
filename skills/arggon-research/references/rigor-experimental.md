# Rigor experimental (nivel SOTA en ML/IA)

La diferencia entre un resultado creíble y una ilusión estadística está en el diseño, no en el modelo.

## Replicabilidad frente a reproducibilidad

- **Replicabilidad:** con los mismos datos, código y herramientas, otro equipo obtiene el mismo resultado dentro de un margen pequeño. Exige que datos, modelos y código estén disponibles sin tener que reimplementar nada.
- **Reproducibilidad:** con la información suficiente en el artículo, otro equipo puede reafirmar el hallazgo con una configuración equivalente, aunque los valores exactos difieran.

Una auditoría de experimentos de ML en predicción de defectos de software encontró que **casi la mitad de los estudios no daba información suficiente para reproducirlos**.

## Diseño

- **Test set limpio y separado.** El rendimiento en entrenamiento casi no dice nada sobre generalización; un modelo suficientemente complejo memoriza el conjunto de entrenamiento.
- **Una variable a la vez**, controles y aleatorización cuando aplique, además de grupo de control.
- **Datos barajados e hiperparámetros perturbados** para descartar efectos estocásticos.
- **Múltiples conjuntos de datos estándar** para ampliar la validez externa.
- **Ablaciones** que aísleen la contribución real de cada componente.
- **Aplica la misma evaluación** a tu método y a las líneas base; si la línea base está mal ajustada, la mejora es ficticia.

## Estadística

- Reporta el **número de ejecuciones y semillas**; usa media ± desviación estándar.
- Reporta p-values como **valores continuos**, no como decisiones binarias; incluye umbral de significancia o nivel de confianza.
- Elige la prueba según la distribución: paramétrica (p. ej. t de Student) si se conoce y se cumple; en duda, no paramétrica (**bootstrap** con muestra pequeña, **Wilcoxon** con muchas observaciones).
- **Corrige comparaciones múltiples** (Bonferroni es conservador y fácil de aplicar) y evita el sobreajuste secuencial.
- El tamaño del conjunto de datos debe permitir análisis con potencia suficiente.
- Evalúa la evidencia **a favor y en contra** de la hipótesis inicial, no solo el resultado favorable.

## Benchmarks: no los creas ciegamente

- Si el test set es de acceso libre, no puedes suponer que no se usó en entrenamiento: es «training to the test set».
- Aunque cada persona lo use una sola vez, la comunidad lo reutiliza muchas veces: aumenta la probabilidad de que el mejor modelo simplemente sobreajuste ese test.
- Una mejora pequeña en un benchmark **no es significativa** por defecto.

## Investigación confirmatoria

Distingue exploración de confirmación. Gran parte de la investigación empírica en ML es una mezcla de ambas, lo que limita el valor de la primera y debilita la segunda. Declara qué tipo haces y diseña en consecuencia.

## Checklist rápido (REFORMS)

Para ciencia basada en ML, usa el checklist **REFORMS** y reporta en qué sección o página aparece cada elemento. Verifica al menos:

- [ ] Hipótesis y criterios de éxito declarados antes de los experimentos.
- [ ] Datos, código, modelos y semillas disponibles.
- [ ] Líneas base realistas y recientes, con el mismo protocolo.
- [ ] Número de ejecuciones, media ± desviación y p-values continuos.
- [ ] Corrección de comparaciones múltiples.
- [ ] Ablaciones y pruebas de robustez.
- [ ] Limitaciones y casos de fallo discutidos.

## Fuentes

- How to avoid machine learning pitfalls (arXiv 2108.02497): https://arxiv.org/html/2108.02497v5
- Experimental Standards for Deep Learning in NLP Research (arXiv 2204.06251): https://arxiv.org/abs/2204.06251
- Design Principles for Falsifiable, Replicable and Reproducible Empirical ML Research: https://doi.org/10.4230/oasics.dx.2024.7
- REFORMS checklist (PMC): https://pmc.ncbi.nlm.nih.gov/articles/PMC11092361/
- Why We Must Rethink Empirical Research in ML: https://arxiv.org/html/2405.02200v2
