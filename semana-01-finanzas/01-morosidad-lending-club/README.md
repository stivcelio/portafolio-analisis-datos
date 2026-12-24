# Morosidad en Lending Club: cuando el grado de riesgo no cuenta toda la historia

Análisis de **38.577 préstamos personales reales** concedidos en Estados Unidos
entre 2007 y 2011, para responder una pregunta de negocio: **¿la tasa de interés
que cobra la plataforma compensa el riesgo que asume?**

La respuesta corta es que sí, salvo en un segmento donde no lo hace en absoluto.

| | |
|---|---|
| **Datos** | Lending Club, 39.717 préstamos, 111 columnas, 2007–2011 |
| **Herramientas** | SQL (SQLite), Python (pandas, matplotlib) |
| **Nivel** | Básico — el foco está en SQL y en interpretar bien el resultado |

---

## El hallazgo

Los préstamos destinados a **financiar un negocio propio** (`small_business`)
devolvieron un **0,48 %** sobre el capital colocado a lo largo de toda su vida.
El resto de los préstamos devolvió **10,59 %**.

| | Negocio propio | Resto |
|---|---|---|
| Préstamos | 1.754 | 36.823 |
| Tasa media cobrada | 12,90 % | 11,89 % |
| Morosidad | **27,08 %** | 13,99 % |
| Capital colocado | 22,5 M USD | 393,5 M USD |
| Pérdida | 4,3 M USD | 35,7 M USD |
| Pérdida sobre lo colocado | **19,20 %** | 9,07 % |
| **Retorno total** | **0,48 %** | **10,59 %** |

Lending Club prestó 22,5 millones de dólares a este segmento durante cuatro años
y recuperó prácticamente lo mismo que puso. Cobró un punto más de interés que al
resto, cuando la morosidad era casi el doble.

![Morosidad por destino del préstamo](resultados/03_morosidad_por_proposito.png)

---

## Por qué pasa: el grado no captura este riesgo

La explicación obvia sería que los préstamos de negocio propio simplemente
reciben peores grados, y que el sistema ya los está penalizando. **No es así.**

Al comparar, **dentro de cada grado**, el negocio propio contra todo lo demás,
el patrón se repite en los siete grados sin excepción:

![Negocio propio frente al resto, por grado](resultados/02_small_business_vs_resto.png)

| Grado | Morosidad negocio | Morosidad resto | Tasa negocio | Tasa resto |
|---|---|---|---|---|
| A | 11,5 % | 5,8 % | 7,43 % | 7,33 % |
| B | 26,5 % | 11,6 % | 10,96 % | 11,01 % |
| C | 28,5 % | 16,7 % | 13,51 % | 13,53 % |
| D | 33,0 % | 21,3 % | 15,58 % | 15,67 % |
| E | 35,1 % | 26,2 % | 17,33 % | 17,65 % |
| F | 40,0 % | 31,9 % | 19,64 % | 19,64 % |
| G | 44,7 % | 31,7 % | 20,64 % | 21,44 % |

Las dos últimas columnas son la clave. **La tasa cobrada es prácticamente
idéntica**, con diferencias de centésimas, mientras que la morosidad llega a
duplicarse. Un préstamo de negocio con grado A incumple más (11,5 %) que un
préstamo de grado B que no sea de negocio (11,6 %), pero paga la tasa de un
grado A.

Esto significa que el destino del dinero contiene información de riesgo que el
modelo de scoring no está usando. Tiene sentido: el scoring mira el historial
crediticio **de la persona**, y un negocio que fracasa arrastra a un pagador que
hasta ese momento era impecable.

---

## El grado sí funciona para lo demás

Conviene decirlo, porque el hallazgo anterior no invalida el sistema. Como
ordenamiento de riesgo, el grado funciona bien: la morosidad sube de forma
monótona de la A a la G, sin un solo escalón fuera de sitio.

![Morosidad por grado](resultados/01_morosidad_por_grado.png)

| Grado | Préstamos | Tasa media | Morosidad | Pérdida |
|---|---|---|---|---|
| A | 10.045 | 7,33 % | 5,99 % | 2,35 M USD |
| B | 11.675 | 11,01 % | 12,21 % | 8,54 M USD |
| C | 7.834 | 13,53 % | 17,19 % | 8,71 M USD |
| D | 5.085 | 15,66 % | 21,99 % | 8,25 M USD |
| E | 2.663 | 17,63 % | 26,85 % | 7,04 M USD |
| F | 976 | 19,64 % | 32,68 % | 3,82 M USD |
| G | 299 | 21,31 % | 33,78 % | 1,33 M USD |

---

## Recomendación

1. **Incorporar el destino del préstamo al modelo de precio.** Sobre estos
   datos, el negocio propio pierde 19,20 % del capital colocado frente al 9,07 %
   del resto: unos **10 puntos de diferencia**. Ese es el orden de magnitud del
   ajuste que faltaría, no un punto porcentual.
2. **Revisar también el plazo.** Los préstamos a 60 meses incumplen 25,31 %
   frente a 11,09 % de los de 36 meses. Como los grados malos concentran plazos
   largos, parte de lo que parece riesgo del grado es en realidad riesgo del
   plazo.
3. **No cerrar el segmento.** Con el precio correcto puede ser rentable. El
   problema no es prestar a negocios, es cobrarles como si no lo fueran.

---

## Límites de este análisis

Decirlos importa tanto como el hallazgo.

- **Los datos son de 2007–2011**, es decir, atraviesan la crisis financiera. Un
  negocio pequeño en 2009 enfrentaba condiciones que no son las de hoy. El
  tamaño del efecto no se puede trasladar al presente sin volver a medirlo.
- **Se excluyeron 1.140 préstamos vigentes** (`Current`), porque su resultado
  aún no se conoce. Contarlos como buenos subestimaría la morosidad.
- **El retorno es acumulado, no anualizado.** Un préstamo a 60 meses acumula más
  interés que uno a 36 con la misma tasa anual. La comparación entre negocio
  propio y resto es razonable porque su mezcla de plazo es parecida, pero la
  comparación entre grados sí está afectada: la G tiene 81 % de préstamos a 60
  meses frente al 4 % de la A.
- **Esto es una asociación, no una relación causal demostrada.** El destino del
  préstamo podría estar capturando otra variable no observada, como la
  estabilidad del ingreso. Para afirmar causalidad harían falta controles que
  este análisis no incluye.
- **1.754 préstamos de negocio propio** repartidos en siete grados dejan celdas
  pequeñas: la de grado G tiene 47 casos. La tendencia general es sólida porque
  se repite en los siete grados, pero las cifras de F y G no son precisas.

---

## Cómo reproducirlo

```bash
git clone <url-de-este-repositorio>
cd 01-morosidad-lending-club

pip install -r requirements.txt

python datos/descargar_datos.py    # descarga el CSV original (34 MB)
python scripts/01_cargar_datos.py  # crea datos/lending_club.db
python scripts/02_graficos.py      # genera resultados/
```

Para explorar la base con SQL:

```bash
sqlite3 datos/lending_club.db < sql/02_consultas_negocio.sql
```

O abriendo `datos/lending_club.db` con DB Browser for SQLite o HeidiSQL.

## Estructura

```
.
├── datos/
│   └── descargar_datos.py          Descarga el CSV original
├── sql/
│   ├── 01_esquema.sql              Vista de análisis y reglas de negocio
│   └── 02_consultas_negocio.sql    Las 7 consultas del análisis
├── scripts/
│   ├── 01_cargar_datos.py          CSV -> SQLite, con limpieza documentada
│   └── 02_graficos.py              Gráficos y tablas de resultados
├── resultados/                     PNG y CSV generados
├── GUIA_ESTUDIO.md                 Preguntas de entrevista sobre este proyecto
└── README.md
```

## Fuente de los datos

Lending Club publicó históricamente sus datos de préstamos. El CSV usado aquí
proviene de una copia pública en GitHub y contiene los préstamos de 2007 a 2011
ya anonimizados por la propia plataforma. No contiene información que permita
identificar a ninguna persona.
