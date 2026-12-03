-- extract_cohort.sql  (R2 corrected version)
--
-- Cohort extraction for "An Identity-First Software Architecture for Secure
-- Federated Learning in Healthcare" (MIMIC-IV v3.1).
--
-- Prerequisites:
--   1. MIMIC-IV v3.1 loaded into PostgreSQL following the official build
--      scripts: https://github.com/MIT-LCP/mimic-code
--      Schemas: mimiciv_hosp, mimiciv_icu.
--   2. No derived concepts layer is required for this seven-variable schema.
--
-- What changed in R2 (Reviewer E):
--   * The earlier script kept only the first admission per patient
--     (ROW_NUMBER ... admission_rank = 1). The evaluated cohort, however,
--     contains ALL hospitalizations: 546,028 admissions from 223,452
--     patients. The first-admission filter has been removed.
--   * Sample independence is enforced later, in data_loader.py, by a 90/10
--     GroupShuffleSplit on subject_id: every admission of a patient stays on
--     one side of the split. The split is patient-grouped, not chronological;
--     the evaluated export did not contain admittime.
--   * The feature set is the seven admission-level variables actually used in
--     the paper (Sec. 4.1): age, gender, race, insurance, first_careunit,
--     num_diagnoses, num_procedures. One-hot encoding expands them to 85
--     columns inside data_loader.py.
--
-- Output columns:
--   subject_id, hadm_id, age, gender, race, insurance, first_careunit,
--   num_diagnoses, num_procedures, hospital_expire_flag
--
-- Note: admittime is exported for reference/future chronological splits but is
-- dropped by data_loader.py when present is false; the paper's evaluated split
-- is patient-grouped.

WITH icu_first AS (
    SELECT DISTINCT ON (icu.hadm_id)
        icu.hadm_id,
        icu.first_careunit
    FROM mimiciv_icu.icustays icu
    ORDER BY icu.hadm_id, icu.intime ASC
),
dx AS (
    SELECT hadm_id, COUNT(*) AS num_diagnoses
    FROM mimiciv_hosp.diagnoses_icd
    GROUP BY hadm_id
),
pr AS (
    SELECT hadm_id, COUNT(*) AS num_procedures
    FROM mimiciv_hosp.procedures_icd
    GROUP BY hadm_id
)
SELECT
    a.subject_id,
    a.hadm_id,
    p.anchor_age + (EXTRACT(YEAR FROM a.admittime) - p.anchor_year) AS age,
    p.gender,
    a.race,
    a.insurance,
    icu.first_careunit,
    COALESCE(dx.num_diagnoses, 0)   AS num_diagnoses,
    COALESCE(pr.num_procedures, 0)  AS num_procedures,
    a.hospital_expire_flag
FROM mimiciv_hosp.admissions a
JOIN mimiciv_hosp.patients p
    ON p.subject_id = a.subject_id
LEFT JOIN icu_first icu
    ON icu.hadm_id = a.hadm_id
LEFT JOIN dx
    ON dx.hadm_id = a.hadm_id
LEFT JOIN pr
    ON pr.hadm_id = a.hadm_id
WHERE a.hospital_expire_flag IS NOT NULL
  AND p.anchor_age + (EXTRACT(YEAR FROM a.admittime) - p.anchor_year) >= 18
ORDER BY a.hadm_id;
