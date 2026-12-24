-- =====================================================================
-- Consultas de negocio
-- Proyecto: Morosidad en Lending Club (2007-2011)
--
-- Cada consulta responde una pregunta concreta. El orden va de lo
-- descriptivo a lo que sirve para decidir un precio.
-- Ejecutar despues de scripts/01_cargar_datos.py
-- =====================================================================


-- ---------------------------------------------------------------------
-- 1. Linea base: morosidad y perdida por grado de riesgo
--
-- Pregunta: el grado que asigna Lending Club, ?ordena bien el riesgo?
-- ---------------------------------------------------------------------
SELECT
    grade                                             AS grado,
    COUNT(*)                                          AS prestamos,
    ROUND(AVG(int_rate), 2)                           AS tasa_media_pct,
    ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)       AS morosidad_pct,
    ROUND(SUM(perdida_usd) / 1000000.0, 2)            AS perdida_millones_usd,
    ROUND(SUM(perdida_usd) / SUM(funded_amnt) * 100, 2) AS perdida_sobre_colocado_pct
FROM prestamos_cerrados
GROUP BY grade
ORDER BY grade;


-- ---------------------------------------------------------------------
-- 2. ?La tasa compensa el riesgo?
--
-- retorno_total_pct = (lo cobrado - lo prestado) / lo prestado
-- OJO: es retorno acumulado sobre la vida del prestamo, NO anualizado.
-- Un prestamo a 60 meses acumula mas interes que uno a 36 aunque su
-- tasa anual sea igual, asi que esta columna NO es comparable entre
-- grados sin mirar la mezcla de plazo (consulta 3).
-- ---------------------------------------------------------------------
SELECT
    grade                                              AS grado,
    ROUND(AVG(int_rate), 2)                            AS tasa_media_pct,
    ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)        AS morosidad_pct,
    ROUND(SUM(funded_amnt) / 1000000.0, 1)             AS colocado_millones,
    ROUND(SUM(total_pymnt) / 1000000.0, 1)             AS cobrado_millones,
    ROUND(100.0 * (SUM(total_pymnt) - SUM(funded_amnt))
          / SUM(funded_amnt), 2)                       AS retorno_total_pct
FROM prestamos_cerrados
GROUP BY grade
ORDER BY grade;


-- ---------------------------------------------------------------------
-- 3. El plazo: la variable que explica buena parte de la consulta 2
--
-- Los grados de peor calidad concentran prestamos a 60 meses, y los de
-- 60 meses incumplen mas del doble. Antes de atribuir la diferencia al
-- grado hay que ver cuanto es mezcla de plazo.
-- ---------------------------------------------------------------------
SELECT
    term_meses                                        AS plazo_meses,
    COUNT(*)                                          AS prestamos,
    ROUND(AVG(int_rate), 2)                           AS tasa_media_pct,
    ROUND(AVG(loan_amnt), 0)                          AS monto_medio_usd,
    ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)       AS morosidad_pct
FROM prestamos_cerrados
GROUP BY term_meses
ORDER BY term_meses;

-- Mezcla de plazo dentro de cada grado
SELECT
    grade                                             AS grado,
    COUNT(*)                                          AS prestamos,
    ROUND(100.0 * SUM(CASE WHEN term_meses = 60 THEN 1 ELSE 0 END)
          / COUNT(*), 1)                              AS pct_a_60_meses,
    ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)       AS morosidad_pct
FROM prestamos_cerrados
GROUP BY grade
ORDER BY grade;


-- ---------------------------------------------------------------------
-- 4. Morosidad por proposito del prestamo
--
-- Se filtran los propositos con menos de 300 prestamos: con pocos casos
-- la tasa de morosidad se mueve demasiado por azar.
-- ---------------------------------------------------------------------
SELECT
    purpose                                           AS proposito,
    COUNT(*)                                          AS prestamos,
    ROUND(AVG(int_rate), 2)                           AS tasa_media_pct,
    ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)       AS morosidad_pct,
    ROUND(SUM(perdida_usd) / 1000.0, 0)               AS perdida_miles_usd
FROM prestamos_cerrados
GROUP BY purpose
HAVING COUNT(*) >= 300
ORDER BY morosidad_pct DESC;


-- ---------------------------------------------------------------------
-- 5. EL HALLAZGO: ?el proposito aporta informacion que el grado no tiene?
--
-- Esta es la consulta que convierte el analisis en una decision.
--
-- Si el grado ya resumiera todo el riesgo, dentro de un mismo grado
-- todos los propositos deberian incumplir parecido. Se compara
-- small_business contra el resto, grado por grado.
-- ---------------------------------------------------------------------
SELECT
    grade                                              AS grado,

    SUM(CASE WHEN purpose = 'small_business' THEN 1 ELSE 0 END)
        AS n_small_business,
    ROUND(100.0 * SUM(CASE WHEN purpose = 'small_business' THEN es_moroso ELSE 0 END)
          / NULLIF(SUM(CASE WHEN purpose = 'small_business' THEN 1 ELSE 0 END), 0), 1)
        AS morosidad_small_business_pct,

    SUM(CASE WHEN purpose <> 'small_business' THEN 1 ELSE 0 END)
        AS n_resto,
    ROUND(100.0 * SUM(CASE WHEN purpose <> 'small_business' THEN es_moroso ELSE 0 END)
          / NULLIF(SUM(CASE WHEN purpose <> 'small_business' THEN 1 ELSE 0 END), 0), 1)
        AS morosidad_resto_pct,

    -- Si estas dos tasas son iguales, el grado no esta cobrando el
    -- riesgo extra que si aparece en la morosidad.
    ROUND(AVG(CASE WHEN purpose = 'small_business' THEN int_rate END), 2)
        AS tasa_small_business_pct,
    ROUND(AVG(CASE WHEN purpose <> 'small_business' THEN int_rate END), 2)
        AS tasa_resto_pct

FROM prestamos_cerrados
GROUP BY grade
ORDER BY grade;


-- ---------------------------------------------------------------------
-- 6. Capacidad de pago: morosidad por tramo de ingreso anual
-- ---------------------------------------------------------------------
SELECT
    tramo_ingreso,
    COUNT(*)                                          AS prestamos,
    ROUND(AVG(annual_inc), 0)                         AS ingreso_medio_usd,
    ROUND(AVG(dti), 2)                                AS dti_medio,
    ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)       AS morosidad_pct
FROM prestamos_cerrados
GROUP BY tramo_ingreso
ORDER BY tramo_ingreso;


-- ---------------------------------------------------------------------
-- 7. Cosechas: morosidad por anio de desembolso
--
-- Se incluye la mezcla de plazo porque sin ella la comparacion entre
-- anios enganha: 2010 y 2011 son los unicos anios con prestamos a 60
-- meses, que incumplen mas.
-- ---------------------------------------------------------------------
SELECT
    issue_year                                        AS anio_desembolso,
    COUNT(*)                                          AS prestamos,
    ROUND(100.0 * SUM(CASE WHEN term_meses = 60 THEN 1 ELSE 0 END)
          / COUNT(*), 1)                              AS pct_a_60_meses,
    ROUND(AVG(int_rate), 2)                           AS tasa_media_pct,
    ROUND(100.0 * SUM(es_moroso) / COUNT(*), 2)       AS morosidad_pct
FROM prestamos_cerrados
GROUP BY issue_year
ORDER BY issue_year;
