# Preguntas que me fui haciendo

Mientras analizaba estos datos me surgieron bastantes dudas. Algunas cambiaron el
resultado y otras me obligaron a rehacer cosas. Las dejo aquí escritas porque
creo que explican mejor el proyecto que el informe final.

---

## ¿Qué cuento como préstamo que falló?

La columna de estado tiene tres valores: pagado del todo, dado por perdido, y
vigente. Los dos primeros están claros. El problema era el tercero.

Había 1.140 préstamos que seguían vigentes. Todavía no se sabe cómo van a
terminar. Si los contaba como buenos, bajaba la morosidad artificialmente. Si los
contaba como malos, la inflaba. Al final los dejé fuera y trabajé solo con los
38.577 que ya habían cerrado.

El efecto es pequeño, porque son 1.140 de 39.717. Con todos sería 14,2 % y sin
ellos 14,6 %. Pero prefiero un criterio que se sostenga a uno que dé un número
más redondo.

---

## ¿Y si los préstamos de negocio simplemente tienen peores calificaciones?

Esta fue la duda importante, y la que más tiempo me llevó resolver.

Cuando vi que los préstamos de negocio fallaban el doble, lo primero que pensé
fue que no había hallazgo ninguno: seguramente reciben letras peores, y el
sistema ya los estaba penalizando por esa vía. De ser así, no habría nada que
corregir.

Para comprobarlo dividí los datos por letra y comparé dentro de cada una. Si la
letra ya recogiera ese riesgo, los de negocio con letra A deberían fallar
parecido a los demás de letra A.

No fue así. En las siete letras los de negocio fallan cerca del doble, y la tasa
que pagan es casi idéntica. Ahí entendí que el hallazgo se sostenía.

Esta forma de comprobar tiene nombre, lo busqué después: se llama descartar un
efecto de composición. Es cuando una diferencia entre dos grupos se explica en
realidad por cómo están mezclados por dentro, y no por el grupo en sí.

---

## ¿Podría ser casualidad?

Si el patrón apareciera en una sola letra, lo dudaría bastante. Con 47 casos,
como pasa en la letra G, tres incumplimientos arriba o abajo mueven el porcentaje
varios puntos.

Lo que me hace confiar es que se repite en las siete, siempre en la misma
dirección. Que siete grupos distintos salgan todos hacia el mismo lado por azar
es mucho menos probable.

Dicho eso, las cifras concretas de las letras F y G, con 90 y 47 casos, no son
precisas. La tendencia sí, los números exactos no.

---

## ¿Por qué pasa esto?

Mi explicación es que el sistema de calificación mira el historial de pagos de la
persona. Y una persona puede tener un historial impecable hasta que su negocio
quiebra y arrastra todo lo demás.

O sea, el riesgo no está en el perfil del solicitante, que es lo que el sistema
evalúa. Está en qué va a hacer con el dinero.

---

## ¿Entonces conviene prestar en letra G, que rinde más?

Aquí casi me equivoco, y es el error del que más aprendí.

Al calcular el retorno por letra me salió que la A rinde 7,19 % y la G rinde
13,92 %. La conclusión inmediata sería que la G compensa de sobra su riesgo.

Pero ese retorno es acumulado sobre toda la vida del préstamo, no anual. Y cuando
miré la mezcla de plazos vi el problema: el 81 % de los préstamos de letra G son
a 60 meses, frente a solo un 4 % en la letra A. Los de letra G están cobrando
intereses durante casi el doble de tiempo.

Así que esa comparación no sirve para decidir nada. Lo dejé escrito como
limitación en lugar de sacar una conclusión que no aguanta.

---

## ¿Por qué dejé fuera algunos destinos del préstamo?

Filtré los que tenían menos de 300 préstamos. Con pocos casos el porcentaje se
mueve demasiado por azar y acabas comparando ruido.

El corte en 300 es una decisión mía, no una regla que exista. Lo que me parece
importante es dejarlo dicho, porque cambiando ese número cambian los resultados
que se ven.

---

## ¿Cómo calculé la pérdida en dinero?

Capital prestado menos capital recuperado menos lo que se recuperó después por
cobranza, y solo para los préstamos que se dieron por perdidos.

No incluye el interés que se dejó de ganar, que también es una pérdida pero de
otro tipo. Mencionarlo me parece honesto.

---

## ¿Esto demuestra que el destino del préstamo causa el incumplimiento?

No, y creo que es importante no pasarse de frenada aquí.

Lo que veo es que las dos cosas van juntas. Pero el destino podría estar
reflejando otra variable que no tengo en los datos: la estabilidad del ingreso,
si la persona es autónoma, cuánto tiempo lleva con el negocio. Para hablar de
causa tendría que controlar por todas esas cosas a la vez, y aquí las miro de una
en una.

---

## ¿Qué haría si siguiera con esto?

Tres cosas que me quedaron pendientes:

Anualizar el retorno, para que los plazos sean comparables entre sí y la
comparación entre letras sirva de algo.

Ajustar por el año en que se dio el préstamo, porque 2008 y 2011 no son lo mismo
y ahora los estoy mezclando.

Hacer una regresión logística con el destino como variable, para medir su efecto
controlando por letra, plazo, ingreso y nivel de deuda al mismo tiempo. Eso sí
me diría cuánto aporta el destino por sí solo.

---

## Las técnicas de SQL que usé

**Contar condicionalmente.** Es la base de todo el análisis. En lugar de hacer
varias consultas y comparar a mano, se calcula el porcentaje directamente:

```sql
SELECT grade,
       COUNT(*)                                     AS prestamos,
       SUM(es_moroso)                               AS morosos,
       ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)  AS morosidad_pct
FROM prestamos_cerrados
GROUP BY grade
ORDER BY grade;
```

Un detalle con el que perdí un rato: hay que escribir `100.0` y no `100`. Con el
entero, SQLite hace división entera y todos los porcentajes salen en cero.

**Comparar dos grupos dentro de una misma categoría.** Esta es la consulta con la
que descarté el efecto de composición. La técnica se llama agregación
condicional, y permite tener las dos columnas una al lado de la otra en vez de
hacer dos consultas separadas:

```sql
SELECT grade,
       ROUND(100.0 * SUM(CASE WHEN purpose = 'small_business'
                              THEN es_moroso ELSE 0 END)
             / NULLIF(SUM(CASE WHEN purpose = 'small_business'
                               THEN 1 ELSE 0 END), 0), 1) AS mora_negocio,
       ROUND(100.0 * SUM(CASE WHEN purpose <> 'small_business'
                              THEN es_moroso ELSE 0 END)
             / NULLIF(SUM(CASE WHEN purpose <> 'small_business'
                               THEN 1 ELSE 0 END), 0), 1) AS mora_resto
FROM prestamos_cerrados
GROUP BY grade;
```

El `NULLIF(x, 0)` está ahí porque si en alguna letra no hubiera ningún préstamo
de negocio, el denominador sería cero y la consulta fallaría. Con `NULLIF`
devuelve vacío en vez de romperse.

**Filtrar antes y después de agrupar.** Me costó tener clara la diferencia:

```sql
SELECT purpose, COUNT(*) AS n
FROM prestamos_cerrados
WHERE annual_inc > 30000      -- quita filas ANTES de agrupar
GROUP BY purpose
HAVING COUNT(*) >= 300;       -- quita grupos DESPUÉS de agrupar
```

`WHERE` decide qué préstamos entran. `HAVING` decide qué grupos se muestran una
vez formados. No se pueden intercambiar.

---

## Lo que más me llevo

Que el promedio general se veía perfectamente bien. La morosidad global era del
14,6 % y el sistema de letras ordenaba el riesgo sin fallos. Si me hubiera
quedado ahí, habría concluido que todo estaba correcto.

El segmento que perdía dinero solo apareció cuando partí los datos por el lado
correcto. Y después tuve que comprobar que no fuera un espejismo antes de darlo
por bueno.
