# Ensambles de predicciones

Los experimentos estudian cómo cambia la ganancia bancaria al promediar semillas, combinar familias de modelos e incorporar regresión logística. **La mejora más consistente frente al baseline aparece al aumentar la cantidad de semillas de LightGBM.** La regresión logística presenta aumentos medios en algunas composiciones con promedio ponderado, aunque su aporte frente a las mismas referencias sin LR todavía no queda confirmado estadísticamente.

## Evaluación de los ensambles

El **baseline es un promedio simple de las primeras 10 semillas de LightGBM**, según el orden guardado para cada primigenia. Cada configuración se evalúa sobre las mismas ocho primigenias. Al aumentar el tamaño de un ensamble se conservan las semillas anteriores y se agregan nuevas, sin reposición.

La evaluación corresponde a junio de 2021. La medida de comparación es el **máximo de la curva de ganancia suavizada**, con un radio de 500 envíos, calculado por separado para cada primigenia. La media y la desviación estándar (SD) describen esos ocho máximos. Las ganancias se expresan en millones, indicados con **M**.

Los contrastes son Wilcoxon pareados bilaterales sobre las ocho primigenias. Las tablas identifican los p-valores crudos y los ajustados por Benjamini-Hochberg. Los contrastes de ganancia no evalúan la significancia de los cambios en la SD.

## Tamaño de los ensambles de LightGBM

En [1_semillas_lgbm.ipynb](1_semillas_lgbm.ipynb), las secciones 6.4 y 6.5 muestran las curvas y las distribuciones de ganancias por tamaño. La sección 6.6 contiene las comparaciones pareadas frente al baseline.

Se mantienen fijos el dataset, la familia y los hiperparámetros. El experimento modifica únicamente la cantidad de semillas que integran el promedio simple.

| Semillas LGBM | Ganancia media | SD entre primigenias | Cambio medio frente al baseline |
|---:|---:|---:|---:|
| **10 — Baseline** | **496,86 M** | **2,36 M** | **—** |
| 20 | 498,22 M | 2,04 M | +1,36 M |
| 30 | 498,78 M | 1,89 M | +1,92 M |
| **50** | **499,57 M** | **1,72 M** | **+2,72 M** |
| 75 | 499,55 M | 1,59 M | +2,70 M |
| 100 | 499,37 M | 1,53 M | +2,51 M |

Las cinco configuraciones con más de 10 semillas mejoran la ganancia del baseline en los contrastes ajustados. Los dos incrementos intermedios, de 20 a 30 y de 30 a 50 semillas, se evalúan también por separado. El ajuste siguiente considera conjuntamente los siete contrastes.

| Comparación de semillas | p crudo | p ajustado B-H |
|:---|---:|---:|
| 10 vs. 20 | 0,0156250 | 0,0218750 |
| 10 vs. 30 | 0,0156250 | 0,0218750 |
| 10 vs. 50 | 0,0078125 | 0,0182292 |
| 10 vs. 75 | 0,0078125 | 0,0182292 |
| 10 vs. 100 | 0,0078125 | 0,0182292 |
| 20 vs. 30 | 0,1093750 | 0,1276042 |
| 30 vs. 50 | 0,1953125 | 0,1953125 |

**El beneficio combina mayor ganancia y menor dispersión.** Entre 10 y 50 semillas, la ganancia media pasa de 496,86 M a 499,57 M, un aumento del 0,55%. La SD pasa de 2,36 M a 1,72 M, una reducción descriptiva del 27,1%. Con 100 semillas, la SD alcanza 1,53 M, un 35,2% menos que en el baseline.

El aumento de la ganancia no es indefinido ni estrictamente monótono. Entre los tamaños probados, 50 semillas obtiene la mayor media, mientras que 75 y 100 mantienen niveles similares y una SD menor. El resultado favorece ampliar el ensamble para ganar estabilidad, sin asumir que cada nueva tanda mejorará su media.

**Los contrastes no identifican un salto estadísticamente confirmado de 20 a 30 ni de 30 a 50 semillas.** Que 50 semillas obtenga la mayor media observada no demuestra que sea un tamaño óptimo ni que esas ampliaciones individuales sean necesarias. Sí existe evidencia de mejora para cada uno de los tamaños mayores frente a las 10 semillas del baseline.

La última sección de [1_semillas_lgbm.ipynb](1_semillas_lgbm.ipynb), dedicada a comparar el ensamble con sus integrantes, responde otra pregunta: promediar las predicciones mejora frente al promedio de las ganancias individuales de esas mismas semillas. Esto ocurre en los ocho tamaños evaluados, con p-valor bilateral crudo de 0,0078125 en cada tamaño. Ese resultado respalda el ensamble de semillas, pero utiliza una referencia distinta del baseline de 10 LGBM.

## Aporte de regresión logística

En [3_comb_modelos.ipynb](3_comb_modelos.ipynb), la **sección 6.4** estudia ensambles de 4, 10 y 20 predicciones con una única predicción de regresión logística. LR ocupa una posición: reemplaza un árbol, sin aumentar el tamaño total. Se comparan promedio simple, promedio ponderado y stacking.

Para evaluar el aporte de LR, cada configuración se contrasta con su referencia sin LR, del mismo tamaño. En las mezclas se mantiene el método de ensamble. Las referencias de una sola familia utilizan promedio simple.

### ¡Un modelo lineal no se le niega a nadie!

**Las señales más interesantes aparecen al reemplazar una predicción de XGBoost por LR dentro de mezclas de LGBM y XGBoost, utilizando promedio ponderado.** Se observa un aumento medio tanto con 10 integrantes como con 20. Las siguientes configuraciones tienen, además, una media superior a la del baseline general.

| Referencia sin LR | Ensamble con LR, promedio ponderado | Media sin LR | Media con LR | Cambio medio | p crudo | p ajustado B-H |
|:---|:---|---:|---:|---:|---:|---:|
| 5 LGBM + 5 XGB, promedio ponderado | **5 LGBM + 4 XGB + 1 LR** | 495,91 M | **497,45 M** | **+1,54 M** | 0,0546875 | 0,2187500 |
| 10 LGBM + 10 XGB, promedio ponderado | **10 LGBM + 9 XGB + 1 LR** | 496,60 M | **497,07 M** | **+0,47 M** | 0,0546875 | 0,2187500 |
| 20 LGBM, promedio simple | **19 LGBM + 1 LR** | 498,22 M | **498,46 M** | **+0,24 M** | 0,6406250 | 0,7687500 |

Los p-valores de esta tabla comparan cada ensamble con su referencia sin LR. Benjamini-Hochberg considera las 12 composiciones evaluadas con promedio ponderado, incluyendo las que no mejoran. En las dos mezclas de árboles, la ganancia aumenta en seis de las ocho primigenias, pero **ninguna de estas mejoras alcanza significancia al 5%, incluso antes del ajuste**.

La repetición de aumentos medios al sustituir un XGB por LR justifica profundizar esa línea. Por ahora es una señal exploratoria: no permite afirmar que incorporar LR mejore de forma consistente a la mezcla original.

El caso **19 LGBM + 1 LR** ayuda a distinguir las dos referencias. Su media de 498,46 M supera los 496,86 M del baseline de 10 LGBM, con p crudo de 0,0078125 y p ajustado de 0,0234375 al considerar las 12 composiciones con promedio ponderado frente a ese baseline. Sin embargo, la diferencia frente a **20 LGBM** no es significativa. Superar el baseline no prueba por sí solo que la mejora se deba a LR: el aumento de tamaño de LGBM ya ofrece una mejora confirmada.

### El método de ensamble modifica el resultado

El promedio ponderado reduce la influencia de LR respecto de darle el mismo peso que a cada árbol. Su peso efectivo depende del tamaño y de las familias presentes. Esto resulta relevante porque una única predicción representa una fracción mucho mayor del ensamble cuando hay pocos integrantes.

En las comparaciones de métodos de la sección 6.4 de [3_comb_modelos.ipynb](3_comb_modelos.ipynb), **el promedio ponderado supera al promedio simple en cuatro de las doce composiciones con LR**, con Wilcoxon bilateral y ajuste Benjamini-Hochberg sobre esos doce contrastes al 5%. No se observa ningún caso significativo en sentido contrario. Esta ventaja demuestra que importa cómo se ponderan esas composiciones; no demuestra, por separado, que LR aporte una mejora frente a retirarla.

En stacking, el coeficiente asignado a la predicción base de LR es **cero** en los metamodelos de LGBM + LR, XGB + LR y LGBM + XGB + LR. Por lo tanto, los cambios observados en esos ensambles no pueden atribuirse a un aporte directo de LR. Al reemplazar un árbol también cambia el conjunto de predicciones restantes.

La continuación más concreta es explorar la regresión logística con distintos niveles de regularización, solvers y configuraciones, y comprobar si los aumentos medios de las mezclas se sostienen en otras evaluaciones.

## Combinaciones que no aportaron una mejora adicional

### Semillas de XGBoost

[2_semillas_xgb.ipynb](2_semillas_xgb.ipynb), secciones 6.4 a 6.6, muestra que ampliar el ensamble estabiliza la ganancia dentro de XGBoost, pero la familia no alcanza el baseline de LGBM. No se obtuvo una alternativa competitiva a los ensambles de LightGBM.

### Mezclas de LightGBM y XGBoost

En [3_comb_modelos.ipynb](3_comb_modelos.ipynb), secciones **6.1 y 6.2**, incorporar XGBoost no muestra una ventaja consistente frente a usar LGBM solo. Algunas mezclas grandes sí superan el baseline de 10 LGBM, pero ese contraste no demuestra complementariedad entre familias: ampliar LGBM también lo supera. Al comparar composiciones del mismo tamaño no aparece una mejora consistente por agregar XGBoost.

### Tabular Foundation Model

La sección **6.3** de [3_comb_modelos.ipynb](3_comb_modelos.ipynb) no obtuvo mejoras al incorporar TFM. Su inclusión deterioró la ganancia frente a las referencias sin TFM. El experimento representa únicamente a **TabICL-v2**, cuyo entrenamiento estuvo fuertemente limitado por tiempo y hardware.

### Toda la biblioteca

La sección **6.5** de [3_comb_modelos.ipynb](3_comb_modelos.ipynb) combina hasta 100 LGBM, 80 XGB, 10 TFM y una LR. Incorporar toda la biblioteca no superó a LGBM con múltiples semillas. El stacking tampoco ofreció una ventaja consistente sobre los métodos de promedio.

## Interpretación de los resultados

**Aumentar las semillas de LGBM es la intervención con respaldo más claro frente al baseline.** Los tamaños de 20 a 100 mejoran significativamente a 10 semillas. A medida que crece el ensamble, el beneficio pasa a concentrarse en reducir la dispersión, mientras la ganancia media se aproxima a una meseta.

**LR merece una exploración más profunda como complemento, especialmente en mezclas ponderadas de árboles.** Los aumentos medios observados son compatibles con un aporte útil, pero los contrastes actuales no lo confirman. Su efecto debe distinguirse tanto del aumento de tamaño de LGBM como de la ventaja del promedio ponderado frente al promedio simple.

Cuando no existe un ganador consistente, **el promedio simple es la opción por parsimonia**. Los resultados favorecen utilizar LGBM con múltiples semillas como referencia para evaluar cualquier complejidad adicional. No demuestran que esa referencia sea insuperable.

La evaluación cubre un único mes y ocho primigenias. Además, la predicción de LR y el pool de TFM se reutilizan entre primigenias: esas repeticiones no representan ocho entrenamientos independientes de esas familias. Confirmar los resultados en otros períodos permitiría evaluar su generalización.
