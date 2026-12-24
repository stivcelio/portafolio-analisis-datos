# Guía de estudio: cómo defender este proyecto en una entrevista

No memorices las cifras. Memoriza **tres**: 27 % de morosidad en negocio propio,
0,48 % de retorno, y el patrón se repite en los **siete** grados. Con eso
reconstruyes el resto.

---

## El resumen de 45 segundos

Cuando te pregunten "cuéntame un proyecto tuyo", esto es lo que dices:

> Analicé 38.577 préstamos reales de Lending Club para ver si la tasa de interés
> compensaba el riesgo. En general sí, pero encontré un segmento donde no:
> los préstamos para financiar un negocio propio incumplen un 27 % frente al 14 %
> del resto, y sin embargo se les cobra prácticamente la misma tasa. El resultado
> es que ese segmento devolvió un 0,48 % sobre el capital colocado, frente al
> 10,6 % del resto.
>
> Lo interesante es que no es un problema de clasificación: comparé el negocio
> propio contra el resto dentro de cada grado de riesgo, y en los siete grados
> incumple cerca del doble con la misma tasa. O sea, el destino del préstamo
> contiene información de riesgo que el scoring no está usando.

Si te dejan seguir, añade la limitación: son datos de 2007 a 2011, atraviesan la
crisis, así que el tamaño del efecto no se traslada directo a hoy.

---

## Preguntas que te van a hacer

### Sobre las decisiones del análisis

**¿Por qué excluiste los préstamos "Current"?**
Porque su resultado todavía no se conoce. Si los cuento como buenos, subestimo
la morosidad; si los cuento como malos, la inflo. Lo estándar en análisis de
cosechas es trabajar solo con préstamos cerrados. Eran 1.140 de 39.717, así que
el impacto es pequeño, pero el criterio es el correcto.

**¿Cómo definiste la morosidad?**
Como `loan_status = 'Charged Off'`, es decir, el préstamo que la plataforma dio
por perdido. No usé moras transitorias porque en este dataset no están
disponibles de forma consistente.

**¿Por qué filtraste los propósitos con menos de 300 préstamos?**
Con pocos casos la tasa de morosidad se mueve mucho por azar. Con 50 préstamos,
tres incumplimientos de diferencia mueven la tasa seis puntos. El corte en 300 es
una decisión mía, no una regla; lo importante es que sea explícito.

**¿Cómo calculaste la pérdida?**
Capital desembolsado menos capital recuperado menos recuperaciones posteriores,
solo para los préstamos perdidos. No incluye el interés dejado de percibir, que
sería el coste de oportunidad.

### Sobre el hallazgo

**¿Cómo sabes que no es simplemente que esos préstamos tengan peor grado?**
Esa fue justo la pregunta que me hice. Si el grado ya capturara ese riesgo,
dentro de un mismo grado todos los propósitos deberían incumplir parecido.
Comparé negocio propio contra el resto grado por grado, y el patrón se mantiene
en los siete, con las tasas de interés prácticamente iguales. Eso descarta que
sea un efecto de composición.

**¿Y si fuera casualidad?**
Con un solo grado sí lo dudaría. Que se repita en siete grados independientes, en
la misma dirección, es mucho menos probable que ocurra por azar. Dicho eso, las
celdas de F y G tienen 90 y 47 casos, así que esas dos cifras concretas no son
precisas. La tendencia general sí es sólida.

**¿Por qué crees que pasa?**
Porque el scoring evalúa el historial crediticio de la persona, y un negocio que
fracasa arrastra a un pagador que hasta entonces era bueno. El riesgo no está en
el perfil del solicitante, está en el destino del dinero.

**¿Qué recomendarías?**
Incorporar el destino al modelo de precio, con un ajuste del orden de 10 puntos,
que es la diferencia en pérdida sobre capital colocado. No cerrar el segmento:
el problema no es prestar a negocios, es cobrarles como si no lo fueran.

### Las preguntas difíciles

**¿Esto demuestra que el destino causa el incumplimiento?**
No. Es una asociación. El destino podría estar capturando otra variable que no
observo, como la estabilidad del ingreso o si la persona es autónoma. Para
afirmar causalidad necesitaría controlar por esas variables, y este análisis no
lo hace.

**Dices que el grado A rinde 7,19 % y el G 13,92 %. ¿Entonces conviene prestar
en G?**
Ahí hay una trampa que yo mismo tuve que corregir. Ese retorno es acumulado
sobre la vida del préstamo, no anualizado. El 81 % de los préstamos de grado G
son a 60 meses frente al 4 % en grado A, así que el G acumula interés durante
casi el doble de tiempo. Sin anualizar, esa comparación no sirve para decidir.
Lo dejé documentado como limitación en vez de sacar una conclusión que no
aguanta.

**¿Estos datos siguen siendo válidos?**
Para aprender el método, sí. Para decidir precios hoy, no. Son de 2007 a 2011 y
atraviesan la crisis financiera. Lo que sí se traslada es la pregunta: vale la
pena comprobar si el destino del préstamo sigue aportando riesgo no cobrado.

**¿Qué harías distinto con más tiempo?**
Tres cosas. Anualizar el retorno para que los plazos sean comparables. Ajustar
por el año de desembolso, porque 2008 y 2011 no son lo mismo. Y una regresión
logística con el destino como variable, para medir su efecto controlando por
grado, plazo, ingreso y DTI a la vez, en lugar de uno por uno.

---

## Conceptos que debes saber explicar

| Concepto | En una frase |
|---|---|
| **Morosidad (charge-off)** | El préstamo que la entidad da por perdido y saca de su balance. |
| **Cosecha (vintage)** | Grupo de préstamos concedidos en el mismo periodo, que se siguen juntos para comparar manzanas con manzanas. |
| **DTI** | Deuda mensual dividida entre ingreso mensual: cuánto de lo que gana la persona ya está comprometido. |
| **Scoring / grado** | Calificación que resume el riesgo del solicitante en una letra, y que determina la tasa. |
| **Sesgo de supervivencia** | Mirar solo lo que sobrevivió. Aquí aparecería si no excluyera los préstamos vigentes. |
| **Efecto de composición** | Cuando una diferencia entre grupos se explica por su mezcla interna y no por el grupo en sí. Es lo que descarté comparando dentro de cada grado. |
| **Asociación vs causalidad** | Que dos cosas vayan juntas no prueba que una cause la otra. |

---

## SQL que debes poder escribir en una pizarra

**Tasa de morosidad por grupo.** El patrón más repetido en entrevistas:

```sql
SELECT grade,
       COUNT(*)                                     AS prestamos,
       SUM(es_moroso)                               AS morosos,
       ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)  AS morosidad_pct
FROM prestamos_cerrados
GROUP BY grade
ORDER BY grade;
```

Dos detalles que se preguntan: el `100.0` con decimal fuerza división real en
lugar de entera, y `SUM(CASE WHEN ... THEN 1 ELSE 0 END)` es la forma portátil
de contar condicionalmente.

**Comparar dos grupos dentro de una misma categoría.** Esta es la consulta del
hallazgo, y la técnica se llama agregación condicional:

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

`NULLIF(x, 0)` evita la división por cero: si el denominador es 0 devuelve NULL
en lugar de fallar.

**HAVING frente a WHERE.** Te lo van a preguntar:

```sql
SELECT purpose, COUNT(*) AS n
FROM prestamos_cerrados
WHERE annual_inc > 30000      -- filtra filas ANTES de agrupar
GROUP BY purpose
HAVING COUNT(*) >= 300;       -- filtra grupos DESPUÉS de agrupar
```

---

## Antes de la entrevista

Abre `datos/lending_club.db` y ejecuta tú mismo las consultas de
`sql/02_consultas_negocio.sql`. Cambia algo: prueba con `home_ownership` en vez
de `purpose`, o separa por plazo. Si puedes modificar el análisis y explicar lo
que sale, lo entendiste. Si solo puedes recitar el README, no.
