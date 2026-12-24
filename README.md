# Portafolio de análisis de datos

Aquí reúno los análisis que voy haciendo sobre datos públicos reales.

Mi forma de trabajar es siempre la misma: parto de una pregunta concreta, busco
datos que puedan responderla, y no me quedo en el primer número que sale. Cuando
encuentro algo raro, me pregunto si hay otra explicación más simple antes de dar
por bueno el hallazgo. Lo que aprendí haciendo esto es que un promedio puede
esconder perfectamente un grupo donde se está perdiendo dinero, y que encontrarlo
es cuestión de partir los datos por el lado correcto.

Todos los proyectos se pueden reproducir. Se clonan, se ejecutan dos o tres
comandos y salen las mismas cifras que aparecen en cada informe.

**Contacto:** [LinkedIn](#) · [correo](#)

---

## Finanzas y crédito

### [Morosidad en Lending Club](finanzas-y-credito/morosidad-lending-club)

Revisé 38.577 préstamos reales para ver si la plataforma cobraba intereses
acordes al riesgo que asumía. En general sí, pero encontré un segmento donde no:
los préstamos para financiar un negocio propio fallan el 27 %, casi el doble que
el resto, y pagan prácticamente la misma tasa. Ese grupo devolvió apenas un
0,48 % sobre los 22,5 millones colocados.

Lo que más me costó fue descartar la explicación fácil. Pensé que esos préstamos
simplemente tendrían peores calificaciones y que el sistema ya los estaba
penalizando, así que lo comprobé calificación por calificación. No era eso: el
patrón se repite en las siete, con tasas idénticas. Eso significa que el destino
del dinero lleva información de riesgo que el sistema de calificación no está
usando.

*SQL · Python · SQLite*

---

## Cómo organizo cada proyecto

Cada carpeta lleva dentro:

- **README.md** — la pregunta, lo que encontré, por qué pasa y qué no puedo
  afirmar con estos datos
- **PREGUNTAS_Y_RESPUESTAS.md** — las dudas que me fueron saliendo mientras
  analizaba, y cómo las resolví
- **sql/** — las consultas, comentadas
- **scripts/** — la carga y limpieza de datos, y los gráficos
- **resultados/** — lo que sale al ejecutarlo

Los datos no los subo al repositorio. Son archivos grandes y públicos, así que
dejo un script que los descarga.

## Lo que uso

SQL (SQLite, PostgreSQL, MySQL) · Python con pandas y matplotlib · Git

Estoy aprendiendo PySpark y Databricks, y los iré incorporando en los próximos
proyectos.
