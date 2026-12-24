-- =====================================================================
-- Vista de analisis: prestamos con resultado conocido
-- =====================================================================
--
-- DECISION CLAVE DEL ANALISIS
--
-- loan_status tiene tres valores:
--   Fully Paid   (32.950) -> el cliente pago todo
--   Charged Off  ( 5.627) -> el prestamo se dio por perdido
--   Current      ( 1.140) -> el prestamo sigue vigente
--
-- Los prestamos "Current" NO entran en el calculo de morosidad. Todavia
-- no sabemos como van a terminar: contarlos como buenos subestima la
-- morosidad, y contarlos como malos la infla. Excluirlos es la practica
-- estandar en analisis de cosechas de credito.
--
-- Esto importa: con los 39.717 prestamos la morosidad "aparente" seria
-- 14,2%; sobre los 38.577 cerrados es 14,6%. La diferencia es pequena,
-- pero prefiero un criterio que se sostenga a un numero mas redondo.
-- =====================================================================

DROP VIEW IF EXISTS prestamos_cerrados;

CREATE VIEW prestamos_cerrados AS
SELECT
    id,
    loan_amnt,
    funded_amnt,
    term_meses,
    int_rate,
    installment,
    grade,
    sub_grade,
    emp_length_anios,
    home_ownership,
    annual_inc,
    verification_status,
    issue_date,
    issue_year,
    purpose,
    addr_state,
    dti,
    delinq_2yrs,
    inq_last_6mths,
    open_acc,
    pub_rec,
    revol_bal,
    revol_util,
    total_acc,
    total_pymnt,
    total_rec_prncp,
    recoveries,
    loan_status,

    -- Variable objetivo: 1 si el prestamo se perdio, 0 si se pago.
    CASE WHEN loan_status = 'Charged Off' THEN 1 ELSE 0 END AS es_moroso,

    -- Perdida real en dolares: lo prestado menos lo recuperado del capital.
    -- Solo tiene sentido en prestamos morosos.
    CASE
        WHEN loan_status = 'Charged Off'
        THEN ROUND(funded_amnt - total_rec_prncp - recoveries, 2)
        ELSE 0
    END AS perdida_usd,

    -- Tramos de ingreso anual, para cruzar morosidad con capacidad de pago.
    CASE
        WHEN annual_inc <  40000 THEN '1. Menos de 40k'
        WHEN annual_inc <  60000 THEN '2. 40k - 60k'
        WHEN annual_inc <  85000 THEN '3. 60k - 85k'
        WHEN annual_inc < 120000 THEN '4. 85k - 120k'
        ELSE                          '5. 120k o mas'
    END AS tramo_ingreso

FROM prestamos
WHERE loan_status IN ('Fully Paid', 'Charged Off');
