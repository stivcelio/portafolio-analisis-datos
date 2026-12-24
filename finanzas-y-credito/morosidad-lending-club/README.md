# Morosidad en Lending Club

## Qué quería averiguar

Cuando una entidad presta dinero sabe que una parte no se la van a devolver. Por
eso cobra intereses: lo que gana con los que pagan tiene que cubrir lo que pierde
con los que no. Si se equivoca y le cobra poco a un grupo que falla mucho, pierde
dinero sin enterarse, porque el promedio general sigue viéndose bien.

Quería ver si eso estaba pasando en algún lado. Usé el historial público de
Lending Club, una plataforma estadounidense de préstamos entre particulares, con
**38.577 préstamos reales** concedidos entre 2007 y 2011 de los que ya se sabe
cómo terminaron.

La plataforma le pone una letra a cada solicitante, de la A a la G. La A es el
más confiable y la G el más riesgoso, y según la letra le cobra más o menos
interés. La pregunta era si ese sistema estaba haciendo bien su trabajo.

---

## Lo primero que miré: ¿funciona el sistema de letras?

Sí, y bastante bien. La morosidad sube de forma ordenada de la A a la G, sin un
solo escalón fuera de sitio.

![Morosidad por grado](resultados/01_morosidad_por_grado.png)

| Letra | Préstamos | Tasa media | Fallan | Pérdida |
|---|---|---|---|---|
| A | 10.045 | 7,33 % | 5,99 % | 2,35 M USD |
| B | 11.675 | 11,01 % | 12,21 % | 8,54 M USD |
| C | 7.834 | 13,53 % | 17,19 % | 8,71 M USD |
| D | 5.085 | 15,66 % | 21,99 % | 8,25 M USD |
| E | 2.663 | 17,63 % | 26,85 % | 7,04 M USD |
| F | 976 | 19,64 % | 32,68 % | 3,82 M USD |
| G | 299 | 21,31 % | 33,78 % | 1,33 M USD |

Hasta aquí todo normal. Si me hubiera quedado con esto, la conclusión habría sido
que el sistema está bien calibrado y no hay nada más que decir.

---

## Donde apareció el problema

Decidí mirar también para qué pedía la gente el dinero, porque me pareció que
podía importar. Y ahí salió algo que no esperaba.

![Morosidad por destino del préstamo](resultados/03_morosidad_por_proposito.png)

Los préstamos pedidos para **financiar un negocio propio** fallan un 27,08 %,
mientras que el resto falla un 13,99 %. Casi el doble. Pero la tasa que se les
cobra es de 12,90 % frente a 11,89 %: apenas un punto de diferencia.

Las cuentas no salen:

| | Negocio propio | Resto |
|---|---|---|
| Préstamos | 1.754 | 36.823 |
| Tasa media | 12,90 % | 11,89 % |
| Fallan | **27,08 %** | 13,99 % |
| Dinero prestado | 22,5 M USD | 393,5 M USD |
| Dinero perdido | 4,3 M USD | 35,7 M USD |
| Pérdida sobre lo prestado | **19,20 %** | 9,07 % |
| **Lo que se ganó en total** | **0,48 %** | **10,59 %** |

La plataforma prestó 22,5 millones de dólares a ese segmento durante cuatro años
y recuperó casi exactamente lo mismo que puso. Un 0,48 %. Con el resto de los
préstamos ganó un 10,59 %.

---

## La explicación que tuve que descartar

Mi primera reacción fue pensar que no había ningún misterio: seguramente esos
préstamos reciben peores letras, y el sistema ya los está castigando por otra
vía. Si fuera así, no habría nada que corregir.

Para salir de dudas comparé los préstamos de negocio contra el resto **dentro de
cada letra por separado**. Es decir, cogí solo los de letra A y vi cómo fallaban
los de negocio frente a los demás de letra A. Después lo mismo con la B, la C, y
así hasta la G. Si la letra ya estuviera recogiendo ese riesgo, dentro de un
mismo grupo las dos barras deberían quedar a la misma altura.

![Negocio propio frente al resto, dentro de cada letra](resultados/02_small_business_vs_resto.png)

| Letra | Fallan (negocio) | Fallan (resto) | Tasa (negocio) | Tasa (resto) |
|---|---|---|---|---|
| A | 11,5 % | 5,8 % | 7,43 % | 7,33 % |
| B | 26,5 % | 11,6 % | 10,96 % | 11,01 % |
| C | 28,5 % | 16,7 % | 13,51 % | 13,53 % |
| D | 33,0 % | 21,3 % | 15,58 % | 15,67 % |
| E | 35,1 % | 26,2 % | 17,33 % | 17,65 % |
| F | 40,0 % | 31,9 % | 19,64 % | 19,64 % |
| G | 44,7 % | 31,7 % | 20,64 % | 21,44 % |

En las siete letras, sin una sola excepción, el negocio propio falla cerca del
doble. Y las dos columnas de la derecha son lo que me terminó de convencer: las
tasas son casi idénticas, con diferencias de centésimas.

Lo que más me llamó la atención es que un préstamo de negocio con letra A falla
más (11,5 %) que un préstamo normal con letra B (11,6 %), pero paga la tasa de un
letra A.

Esto descarta la explicación fácil. El sistema de calificación no está viendo ese
riesgo. Y tiene sentido si uno lo piensa: la calificación mira el historial de
pagos **de la persona**, y alguien puede tener un historial impecable hasta que su
negocio quiebra y se lo lleva todo por delante. El riesgo no está en el perfil del
solicitante, está en el destino del dinero.

---

## Qué haría con este resultado

**Cobrar más a ese segmento.** La diferencia real de pérdida es de unos **10
puntos porcentuales**, de 9,07 % a 19,20 % sobre el dinero prestado. Ese es el
orden de magnitud del ajuste, no un punto.

**Mirar también el plazo.** De paso encontré que los préstamos a 60 meses fallan
un 25,31 % frente al 11,09 % de los de 36 meses. Y como las letras malas
concentran plazos largos, parte de lo que parece riesgo de la letra en realidad
es riesgo del plazo.

**No cerrar el segmento.** Con el precio correcto puede ser rentable. El problema
no es prestar a negocios, es cobrarles como si no lo fueran.

---

## Lo que estos datos no me permiten afirmar

Esto me parece tan importante como lo anterior, así que lo pongo completo.

**Son datos de 2007 a 2011**, o sea que atraviesan la crisis financiera. Un
negocio pequeño en 2009 se enfrentaba a algo que no es lo de hoy. La pregunta
sigue valiendo, pero el tamaño del efecto habría que volver a medirlo con datos
actuales.

**Dejé fuera 1.140 préstamos que seguían vigentes.** Todavía no se sabe cómo van
a terminar. Si los contara como buenos estaría bajando artificialmente la
morosidad, y si los contara como malos la estaría inflando. Lo normal en este
tipo de análisis es trabajar solo con los que ya cerraron.

**El retorno que calculo es acumulado, no anual.** Un préstamo a 60 meses acumula
más interés que uno a 36 aunque la tasa anual sea la misma. Entre negocio propio
y resto la comparación aguanta porque tienen mezclas de plazo parecidas, pero
entre letras no: la G tiene un 81 % de préstamos a 60 meses y la A solo un 4 %.
Por eso no saco ninguna conclusión de comparar el retorno de la A con el de la G.

**Esto es una asociación, no una causa demostrada.** El destino del préstamo
podría estar reflejando otra cosa que no veo en los datos, como la estabilidad
del ingreso o si la persona es autónoma. Para hablar de causa haría falta
controlar por esas variables a la vez, y aquí las miro de una en una.

**Las celdas pequeñas no son precisas.** Los 1.754 préstamos de negocio repartidos
en siete letras dejan grupos chicos: el de letra G tiene 47 casos. La tendencia
general me parece sólida porque se repite siete veces, pero las cifras concretas
de F y G hay que tomarlas con pinzas.

---

## Cómo ejecutarlo

```bash
pip install -r requirements.txt

python datos/descargar_datos.py    # baja el CSV original, 34 MB
python scripts/01_cargar_datos.py  # crea datos/lending_club.db
python scripts/02_graficos.py      # genera la carpeta resultados/
```

Para ver las consultas directamente:

```bash
sqlite3 datos/lending_club.db < sql/02_consultas_negocio.sql
```

También se puede abrir `datos/lending_club.db` con DB Browser for SQLite o
HeidiSQL y explorar a mano.

## Qué hay en cada carpeta

| Carpeta | Qué contiene |
|---|---|
| `datos/` | El script que descarga el CSV. Los datos no van al repositorio |
| `sql/01_esquema.sql` | La vista de análisis, con el criterio de qué cuenta como moroso |
| `sql/02_consultas_negocio.sql` | Las siete consultas, comentadas una por una |
| `scripts/` | Carga y limpieza de datos, y generación de los gráficos |
| `resultados/` | Los gráficos y las tablas que salen al ejecutarlo |

En [PREGUNTAS_Y_RESPUESTAS.md](PREGUNTAS_Y_RESPUESTAS.md) están las dudas que me
fueron apareciendo mientras analizaba y cómo las resolví.

## De dónde salen los datos

Lending Club publicaba sus datos de préstamos. El CSV que uso viene de una copia
pública alojada en GitHub y cubre los préstamos de 2007 a 2011, ya anonimizados
por la propia plataforma. No hay forma de identificar a ninguna persona en ellos.
