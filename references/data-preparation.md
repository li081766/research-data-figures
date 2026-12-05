# Data Preparation and Quality Control

Prepare data before choosing final encodings. The goal is not to "clean until significant" but to make the analysis population, identifiers, units, exclusions and transformations explicit and reproducible.

## 1. Freeze the input and the analysis unit

Record for every table:

- source name, version or download date;
- file checksum and original filename;
- row count, column count and header convention;
- entity represented by one row: sample, replicate, patient, gene, feature, event, edge or long-format observation;
- sample unit versus biological replicate unit;
- parent-child relationships, such as multiple wells from one mouse or multiple events from one patient;
- whether rows are raw observations, aggregated values or one row per group.

Keep the original file immutable. Write filtered and transformed tables to a separate output directory and record every filter with before/after counts.

## 2. Build a data dictionary before plotting

For each column confirm:

| Field | Required description |
|---|---|
| `column` | Exact header used by code |
| `description` | Biological or technical meaning |
| `role` | ID, group, time, dose, outcome, predictor, covariate, weight, denominator or annotation |
| `unit` | Physical unit, scale, denominator and log base where applicable |
| `missing` | Whether blank means missing, not measured, zero, below detection or not applicable |
| `allowed values` | Controlled vocabulary, identifier namespace or numeric range |
| `transformation` | Normalization, log transform, scaling, batch correction or aggregation |

Do not infer these meanings from column names alone. In particular, `pvalue`, `padj`, `fdr`, `qvalue`, `score`, `value`, `mean`, `n` and `count` are not interchangeable.

`prep_data.py` creates a dictionary skeleton with inferred roles. Fill the confirmed role, description, unit and transformation manually or from the study metadata. Example values are disabled by default because tables may contain identifiers or sensitive information.

## 3. Audit table structure and missingness

Check:

- required columns and duplicate column names;
- unique primary/composite keys and duplicate observations;
- leading/trailing whitespace and inconsistent category spelling;
- numeric columns read as strings because of commas, units, `<`, `>` or special missing tokens;
- missingness by column and group, including structural missingness;
- constant or near-constant columns;
- dates, coordinate conventions, genome builds, identifier namespaces and duplicate IDs;
- impossible values, negative denominators, fractions outside [0,1], counts that are not integers, and p values outside [0,1].

Missing values must not be replaced with zero by default. Below-detection values may require a documented censoring rule, not arbitrary imputation.

## 4. Make domain-specific checks explicit

Use a versioned JSON rule file:

```json
{
  "required_columns": ["sample_id", "group", "response"],
  "non_null": ["sample_id", "group", "response"],
  "unique": [["sample_id"], ["patient_id", "timepoint"]],
  "ranges": {
    "response": {"min": 0, "max": 100, "severity": "ERROR"},
    "pvalue": {"min": 0, "max": 1, "severity": "ERROR"}
  },
  "categories": {
    "group": {"values": ["control", "treated"], "case_sensitive": false, "severity": "WARN"}
  }
}
```

Rules are contracts, not universal scientific thresholds. Set them from the assay, study design and data dictionary. A range violation enters a review queue; it is not automatically an outlier to delete.

For each exclusion record:

1. criterion and protocol version;
2. affected row IDs and reason;
3. counts before/after by group;
4. whether the exclusion was blinded to outcome;
5. sensitivity analysis when the decision is ambiguous.

Never remove a sample solely because its outcome is unfavorable or a plot looks cleaner.

## 5. Normalize only with a documented mapping

Common preparation operations:

- **Identifiers**: map to one namespace, preserve the original ID and mapping version, and report unmapped/ambiguous IDs. Do not silently choose the first match.
- **Categories**: trim whitespace and map synonyms through an explicit dictionary; preserve original labels.
- **Units**: convert to one unit using exact factors. Distinguish concentration units, percentages/fractions, raw/normalized counts and log scales.
- **Dates/times**: store the original value and parsed ISO date/time; state time zone and relative-time origin.
- **Coordinates**: record reference assembly, coordinate system and 0/1-based convention before overlap or plotting.
- **Sequences**: preserve sequence headers and check alphabet, length, orientation and duplicates before clustering or modeling.
- **Chemical structures**: preserve original SMILES and record sanitization, salt removal, tautomer and stereochemistry rules separately from the original record.
- **Counts/compositional data**: state library-size normalization, zero handling and denominator; do not apply log transformation without a documented pseudocount/model.
- **Batch effects**: record batch, run order and covariates. Correction must not erase the biological comparison and should generally be fitted without using held-out outcomes.

## 6. Prevent leakage in predictive modeling

Before train/test splitting:

- group replicates, repeated measures, same patient, same compound/scaffold, same sequence family or near-duplicates as appropriate;
- fit imputation, feature selection, scaling, batch correction and oversampling inside each training fold;
- keep test data untouched until model evaluation;
- distinguish internal cross-validation, temporal validation and external validation;
- report prevalence and class imbalance alongside ROC/PR and calibration;
- retain split IDs and random seeds, and verify no duplicate entity crosses folds.

A visualization is not evidence of external validity. Label internal-only results accordingly.

## 7. Recommended workflow

```bash
python scripts/prep_data.py audit data.tsv --output-dir qc --config rules.json
```

Inspect:

- `*.qc.json`: summary and rule findings;
- `*.column_profile.tsv`: types, missingness, uniqueness and ranges;
- `*.issues.tsv`: one row per issue type;
- `*.issue_rows.tsv`: affected 1-based data-row numbers;
- `*.data_dictionary.tsv`: fields to confirm.

Only after reviewing the audit:

```bash
python scripts/prep_data.py clean data.tsv --output-dir qc \
  --strip-whitespace --normalize-missing --drop-exact-duplicates
```

The cleaner never deletes range/category violations or outliers and never imputes values. Use a separate, study-specific script for scientifically justified filtering; preserve its code and exclusion list.

## 7.1 Processed-data workbook required for figure delivery

After plotting, write an `.xlsx` workbook with at least:

- `plotted_data`: the exact rows, aggregated statistics or matrix used by the marks, including group, replicate, uncertainty, threshold and label columns;
- `input_data`: the pre-plotting table after explicit column mapping, when it differs from the plotted summary; for simple charts it may duplicate `plotted_data`;
- `data_dictionary`: column name, dtype, confirmed meaning, unit, transformation and role;
- `figure_metadata`: chart ID/title, input hashes, mapping, filters/exclusions, sample and replicate counts, statistical method, error definition, dimensions, seed and DEMO status.

Keep the corresponding `.source.tsv` as a diff-friendly text copy. Excel is a delivery format, not a substitute for the immutable raw input. If data were aggregated, include both raw observations used for the calculation and the plotted summary when practical. Do not include patient identifiers or unnecessary sensitive columns in the figure workbook.

For registry-driven charts, pass explicit mapping such as `{"group": "treatment", "value": "response"}`. The runtime renames mapped columns but does not implicitly filter missing values, outliers or inconvenient rows; renderers must state any complete-case calculation they perform and record affected row counts.

## 8. Minimal acceptance gate

Before plotting or modeling, be able to answer yes to:

- [ ] Original input is immutable and checksummed.
- [ ] One row's entity and the independent replicate unit are known.
- [ ] Every plotted column has a confirmed meaning, unit and transformation.
- [ ] Missingness, duplicate keys and unmapped IDs have been reviewed.
- [ ] Every exclusion has a rule, count and affected-row record.
- [ ] Denominators and uncertainty definitions are explicit.
- [ ] Predictive splits are group-aware and leakage-safe where relevant.
- [ ] Figure source data will be exported from the final analysis table, not reconstructed from a image.
