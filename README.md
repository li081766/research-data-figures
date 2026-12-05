# research-data-figures

**Data preparation first. Publication-quality scientific figures second.**

A portable, agent-ready skill and Python toolkit for auditing tabular scientific data and creating editable PDF/SVG/PNG figures. It is domain-general: experimental biology, clinical tables, omics, chemistry, environmental data, physical sciences and multivariate analysis.

> **DEMO notice:** the bundled gallery uses deterministic synthetic data only. Values, groups, maps and images demonstrate chart grammar, not scientific findings.

## What is included

- **Data-preparation workflow**: immutable inputs, analysis-unit checks, data dictionary, missingness, duplicate keys, unit/ID conventions, exclusion lineage and leakage-safe splits.
- **`prep_data.py`**: read-only audit plus conservative optional cleaning; row-level issue index and SHA-256 provenance.
- **216 reproducible chart examples**: distributions, comparisons, regression, multivariate matrices, ordination, composition, ranking, prediction, clinical survival, sets, flow, time series, spectra, spatial data, networks, images, genomics, enrichment, circular layouts and complex multipanel figures. Variants represent distinct layouts, facets, directions or statistical views—not recolours.
- **Personal visual system**: 8 pt ticks, 10 pt axis/legend titles, 12 pt figure titles; semantic palettes; automatic full/open/none frame selection.
- **Adaptive physical sizes**: balanced 82–105 mm standard single panels and 183 mm double/multi-panel widths, 89/183 mm in Nature mode, heights based on rows/facets/labels/legends, and semantic aspect rules (equal scales for shared-unit axes and square matrix cells, not for distinct ordination axes).
- **Complete delivery**: processed Excel workbook (`plotted_data`, `input_data` when distinct, `data_dictionary`, `figure_metadata`), runnable Python, embedded-font PDF/SVG, 600 dpi PNG, plotted TSV and machine-readable manifest.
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

Each numbered example includes PDF and SVG with editable text, 600 dpi PNG, `.xlsx`, runnable `.py`, `.source.tsv`, and `.manifest.json` with dimensions and font/text audit. Collision-audit JSON is included where the optional external auditor was available.

Regenerate all examples:

```bash
python scripts/generate_chart_gallery.py            # 001-032
python scripts/generate_chart_gallery_extensions.py # 033-042
python scripts/generate_chart_gallery_more.py       # 043-045
python scripts/generate_charts_extra.py             # 046-216
python scripts/build_gallery_index.py
python scripts/validate_gallery.py
```

Use `GALLERY_OUT=/path/to/output` to write elsewhere. Legacy generators accept `ONLY=chart_histogram` or `ONLY=01`; the registry generator accepts `--start 46 --end 90` and `--only 046,051`. Set `FIGURE_VENUE=nature` for 89 mm legacy single-column output.

## Plot your own data

Audit the input first, then choose an entry from `python scripts/plot_chart.py --list`. Map your column names to the canonical names shown for that chart:

```bash
python scripts/plot_chart.py --chart 053 --data my_data.xlsx \
  --mapping-json '{"group":"treatment","value":"response"}' \
  --output-dir figures/group_mean_ci
```

The output prefix receives `.xlsx`, `.py`, `.pdf`, `.svg`, `.png`, `.source.tsv` and `.manifest.json`, plus `.input.tsv` when pre-plotting input is preserved. Missing required columns fail explicitly; the runtime does not silently drop rows. **046–216 are directly data-driven through this CLI; 001–045 are the original DEMO gallery entries** and require a task-specific adapter around their generator functions (or a newer equivalent, e.g. 049 for jitter/strip charts) before use with real observations. Specialized tree, image, map and composite inputs likewise need a small adapter following the data contract in `references/chart-gallery.md`.

Delivered Python entries prefer an adjacent `.input.tsv`; when only derived `.source.tsv` exists, they use an explicitly labelled precomputed-data replay mode. Gallery DEMO entries rebuild deterministic synthetic data. Inside the repository they run directly; elsewhere set `RESEARCH_DATA_FIGURES_SCRIPTS=/path/to/scripts`.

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
| Standard single / double width | 120 / 183 mm |
| Nature single / double column | 89 / 183 mm |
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
