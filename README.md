# Portafolio de análisis de datos

Stiv Celio — Ingeniería de Sistemas, Universidad Tecnológica del Perú

Proyectos de análisis de datos sobre **datos públicos reales**. Cada uno parte de
una pregunta de negocio concreta, la responde con SQL o Python, y explica tanto
el resultado como sus límites. Todos son reproducibles: se clonan, se ejecuta un
par de comandos y se obtienen las mismas cifras.

**Contacto:** [LinkedIn](#) · [correo](#)

---

## Proyectos

### Semana 1 — Finanzas y crédito

| Proyecto | Pregunta | Herramientas | Nivel |
|---|---|---|---|
| [Morosidad en Lending Club](semana-01-finanzas/01-morosidad-lending-club) | ¿La tasa de interés compensa el riesgo que asume la plataforma? | SQL, Python | Básico |

**Hallazgo principal:** los préstamos para financiar un negocio propio incumplen
un 27 % frente al 14 % del resto, pero pagan prácticamente la misma tasa. El
segmento devolvió un 0,48 % sobre el capital colocado, frente al 10,59 % del
resto. El patrón se repite dentro de los siete grados de riesgo, lo que indica
que el scoring no está capturando ese riesgo.

---

## Cómo está organizado

Cada semana cubre un sector distinto y contiene tres proyectos de dificultad
creciente: básico, intermedio y avanzado.

```
semana-NN-sector/
└── NN-nombre-del-proyecto/
    ├── README.md           Pregunta, hallazgos, el porqué y las limitaciones
    ├── GUIA_ESTUDIO.md     Cómo defender el proyecto en una entrevista
    ├── datos/              Script de descarga (los datos no se versionan)
    ├── sql/                Consultas comentadas
    ├── scripts/            Carga, limpieza y gráficos
    └── resultados/         Gráficos y tablas generados
```

## Criterios que sigo en todos los proyectos

- **Datos reales y públicos.** Nada simulado ni inventado.
- **Una pregunta de negocio**, no un paseo por el dataset.
- **El porqué, no solo el qué.** Un número sin explicación no sirve para decidir.
- **Las limitaciones van escritas**, con el mismo detalle que los hallazgos.
- **Reproducible**, con las instrucciones exactas en cada README.

## Herramientas

SQL (SQLite, PostgreSQL, MySQL) · Python (pandas, matplotlib) · PySpark y
Databricks · Streamlit · Git
