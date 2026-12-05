# Script Catalog

## General workflow

| Script | Purpose |
|---|---|
| `prep_data.py` | Read-only table audit, column profiles, data dictionary, rule violations, row-level issue index, conservative cleaning |
| `nature_style.py` | Physical sizes, typography/frame rules, table reading, hashing, PDF/SVG/PNG export and PDF text/font audit |
| `palettes.py` | Categorical, sequential and diverging palettes with semantic lookup |
| `plot_upset.py` | Standard three-panel UpSet from memberships, long tables or intersection counts |
| `nature_figure_audit.py` | Optional bridge to separately installed `nature-figure` collision/alignment scripts |

## Gallery

| Script | Purpose |
|---|---|
| `generate_chart_gallery.py` | Charts 01–32 and the standard UpSet example |
| `generate_chart_gallery_extensions.py` | Charts 33–42 |
| `generate_chart_gallery_more.py` | Charts 43–45 |
| `build_gallery_index.py` | HTML/JSON index, group sheets, contact sheet and gallery reference |

Set `GALLERY_OUT` to redirect generated outputs. The default is `gallery/` inside the skill/repository root.

## Optional RNA-seq domain tools

| Script | Purpose |
|---|---|
| `plot_rna.py` | PCA, DEG distribution/counts, enrichment, GSEA ridge and Venn |
| `plot_special.py` | Fold-change distributions and real GSEA running profiles |
| `plot_qc.py` | Picard metric summaries |

These preserve useful recipes from an earlier local plotting collection without depending on its directory structure or example data. See `rna-seq-legacy.md`.

## Design references

- `data-preparation.md`: input contracts and QC.
- `chart-selection.md`: relationship-first chart choice.
- `chart-recipes.md`: reusable plotting structures.
- `design-system.md`: typography, palette, frames, marks and layout.
- `statistics-in-figures.md`: uncertainty and statistical encoding.
- `export-illustrator.md`: editable vector export.
- `chart-gallery.md`: all 45 DEMO examples.
- `personal-ppt.md`: optional personal dark slide style.
