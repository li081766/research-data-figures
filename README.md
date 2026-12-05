# research-data-figures

**Data preparation first. Publication-quality scientific figures second.**

A portable, agent-ready skill and Python toolkit for auditing tabular scientific data and creating editable PDF/SVG/PNG figures. It is domain-general: experimental biology, clinical tables, omics, chemistry, environmental data, physical sciences and multivariate analysis.

> **DEMO notice:** the bundled gallery uses deterministic synthetic data only. Values, groups, maps and images demonstrate chart grammar, not scientific findings.

## What is included

- **Data-preparation workflow**: immutable inputs, analysis-unit checks, data dictionary, missingness, duplicate keys, unit/ID conventions, exclusion lineage and leakage-safe splits.
- **`prep_data.py`**: read-only audit plus conservative optional cleaning; row-level issue index and SHA-256 provenance.
- **45 chart examples**: distribution, comparison, regression, multivariate, composition, ranking, prediction, survival, sets, flow, time series, spectra, spatial, networks, images, volcano, Manhattan, OncoPrint, ternary, radar, swimmer, decision curves, UMAP and enrichment.
- **Personal visual system**: 8 pt ticks, 10 pt axis/legend titles, 12 pt figure titles; semantic palettes; automatic full/open/none frame selection.
- **Editable export**: embedded fonts, real PDF/SVG text, 600 dpi PNG, plotted source table and machine-readable manifest.
- **Standard UpSet**: intersection bars, set-size bars and connected membership matrix, with reusable Python API and CLI.
- **Optional RNA-seq recipes**: PCA, DEG, counts, enrichment, GSEA and Venn commands without hard-coded project paths.

## Quick start

Python 3.10+ is recommended. Use a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
```

Audit a table before plotting:

```bash
python scripts/prep_data.py audit examples/measurements.tsv \
  --output-dir qc --config examples/qc_rules.json
```

Review the generated data dictionary and issue rows. Only after review:

```bash
python scripts/prep_data.py clean examples/measurements.tsv \
  --output-dir qc --strip-whitespace --normalize-missing
```

The cleaner does **not** impute missing values, delete outliers, clip ranges or remove rule-violating samples. Exact duplicate removal is opt-in.

## Gallery

Open [`gallery/index.html`](gallery/index.html) in a browser, or view the [contact sheet](gallery/gallery_contact_sheet.jpg).

Each numbered example includes:

- PDF and SVG with editable text;
- 600 dpi PNG;
- `.source.tsv` containing the plotted data;
- `.manifest.json` with dimensions and font/text audit;
- collision-audit JSON where the optional external auditor was available.

Regenerate all examples:

```bash
python scripts/generate_chart_gallery.py
python scripts/generate_chart_gallery_extensions.py
python scripts/generate_chart_gallery_more.py
python scripts/build_gallery_index.py
```

Use `GALLERY_OUT=/path/to/output` to write elsewhere. `ONLY=chart_histogram` selects one base-generator function.

## Use as an agent skill

The repository root contains [`SKILL.md`](SKILL.md) and can be installed as the `research-data-figures` skill in supporting agent products. In TRAE CN, a user-level installation is:

```bash
mkdir -p ~/.trae-cn/skills
cp -R /path/to/research-data-figures ~/.trae-cn/skills/research-data-figures
```

Then ask for a data QC, scientific plot, manuscript figure or chart-type recommendation. Agents should read `references/data-preparation.md` before interpreting a new dataset and `references/chart-selection.md` before choosing an encoding.

## UpSet CLI

Accepted inputs include gene-by-set memberships, `set,gene` long tables and disjoint `sets,count` tables:

```bash
python scripts/plot_upset.py examples/upset_counts.tsv output/upset \
  --max-intersections 12 --height 105
```

For exact membership regions from Python:

```python
from plot_upset import intersections_from_sets, draw_upset

rows, sizes = intersections_from_sets(sets_dict, min_count=1)
fig, source_df, metadata = draw_upset(
    rows, sizes, max_intersections=12, width_mm=183, height_mm=105)
```

Count-table semantics matter: `A&B` must be documented as either the exact A-and-B-only region or inclusive A∩B. The plotting function treats supplied count rows as disjoint combinations.

## Visual defaults

| Element | Default |
|---|---:|
| Tick labels | 8 pt |
| Axis titles | 10 pt |
| Legend title / items | 10 / 8 pt |
| Figure title | 12 pt |
| Single / double column | 89 / 183 mm |
| Full-page canvas | 183 × 247 mm maximum |
| PNG | 600 dpi |
| Manuscript font | Arial, with installed compatible fallbacks for rendering |

See [`references/design-system.md`](references/design-system.md). Chinese labels can fall back to PingFang SC, Noto Sans CJK SC or another installed CJK font; install fonts locally for exact journal appearance.

The palette registry includes journal-inspired categorical sets, ColorBrewer-like ramps and perceptually common scientific maps. Semantic rules matter more than a palette name: categorical for unordered groups, sequential for magnitude and diverging only around a meaningful midpoint.

## Optional collision and alignment audits

`save_figure()` always performs its built-in PDF text/font checks. Independent geometric collision and panel-alignment audits require the separate `nature-figure` scripts:

```bash
export NATURE_FIGURE_SCRIPTS=/path/to/nature-figure/scripts
```

Without this variable, panel-alignment requests are explicitly recorded as skipped rather than silently passed. The shipped gallery includes the audit results already obtained with those external scripts.

## Tests

```bash
python -m pytest -q
```

The tests use small synthetic tables and temporary directories. They do not access the network or real study data.

## Data privacy and scope

- `prep_data.py` does not upload data.
- Example values in profiles are opt-in; identifiers are not included by default.
- Do not commit raw human/patient data, credentials, private study identifiers or unpublished sequences.
- Synthetic examples must remain labelled `DEMO`.
- QC thresholds are study-specific; the included rules are examples, not universal acceptance criteria.
- This package does not infer causality, clinical validity or external generalizability from a plot.

## License

MIT © 2026 research-data-figures contributors. Contact: **li081766@gmail.com**.

Bundled palette data includes ColorBrewer-derived color specifications; see [`NOTICE.md`](NOTICE.md). Third-party Python packages retain their own licenses.
