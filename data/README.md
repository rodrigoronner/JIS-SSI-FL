# data/

This directory is intentionally empty in the repository. MIMIC-IV is
credentialed-access data (PhysioNet Data Use Agreement) and must never be
committed to a public repository, so no dataset ships with this codebase.

## Generating `mortalidade_features.csv`

1. Obtain credentialed access to MIMIC-IV v3.1 via
   [PhysioNet](https://physionet.org/content/mimiciv/) and load it into a
   local PostgreSQL instance using the official
   [mimic-code](https://github.com/MIT-LCP/mimic-code) build scripts.
2. Run [`../sql/extract_cohort.sql`](../sql/extract_cohort.sql) against
   that database and export the result here:

   ```bash
   psql -d mimiciv -f ../sql/extract_cohort.sql \
     -c "\copy (SELECT * FROM cohort_export) TO 'data/mortalidade_features.csv' WITH CSV HEADER"
   ```

   (or run the query interactively in `psql`/pgAdmin and use `\copy` to
   export — see the comment at the bottom of `extract_cohort.sql`).

4. Verify the extraction:

   ```bash
   python -c "import pandas as pd; df = pd.read_csv('data/mortalidade_features.csv'); print(df.shape)"
   ```

The query enforces the paper's inclusion criteria (adult patients, non-null
`hospital_expire_flag`) and returns **all** admissions, not one per patient:
the evaluated cohort has 546,028 admissions from 223,452 patients (11,801
in-hospital deaths, 2.16%). `src/data_loader.py` performs the 90/10 split
grouped by `subject_id`, so every admission of a patient stays on one side.
The evaluated export does not contain `admittime`; the split is therefore
patient-grouped but not chronological (Sec. 4.1/6.3). Any CSV placed in this
folder is covered by `.gitignore` and will never be committed.
