# Optional RNA-seq Plot Recipes

These commands cover common RNA-seq result tables. They are optional domain-specific tools, not requirements for the general data-preparation and visualization workflow. Use real input tables only.

```bash
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"

python scripts/plot_rna.py pca output/pca \
  --input pca.tsv --group condition --var1 64 --var2 19 --ellipse --size single

python scripts/plot_rna.py deg output/deg \
  --input all_DEG.tsv --group tissue --orientation horizontal --size auto

python scripts/plot_rna.py counts output/counts \
  --input counts.tsv --size single --height 90

python scripts/plot_rna.py enrichment output/go \
  --input go.tsv --source source --top-n 5 --max-pvalue 0.05 \
  --size double --height 150

python scripts/plot_rna.py gsea output/gsea \
  --gsea gsea_report.csv --deg deseq2.csv --top-n 8 \
  --size double --height 105

python scripts/plot_rna.py venn output/venn \
  --sets A=a_intersections.txt B=b_intersections.txt C=c_intersections.txt \
  --partitioned --size single --height 70

python scripts/plot_special.py fc output/fc \
  --input fc_long.tsv --category category --group tissue --size single

python scripts/plot_special.py gsea-profile output/profile \
  --input running_es.tsv --size single

python scripts/plot_qc.py metrics_dir output/qc --size double
```

## Family map

| Family | Route | Correction |
|---|---|---|
| PCA | `plot_rna.py pca` | Arbitrary PC columns/groups, variance labels, optional 95% ellipse |
| DEG jitter | `plot_rna.py deg` | All finite records, deterministic jitter, no hidden clipping |
| Common/specific fold change | `plot_special.py fc` | Descriptive box/jitter only; no invalid gene-level replicate t test |
| Up/down counts | `plot_rna.py counts` | Diverging point/lollipop, merged input, labels outside marks |
| Enrichment | `plot_rna.py enrichment` | Explicit raw/adjusted P and FoldEnrichment/RichFactor/GeneRatio semantics |
| GSEA ridge | `plot_rna.py gsea` | Pathway FDR from GSEA; lead-gene log2FC from DE table |
| Venn | `plot_rna.py venn` | Handles disjoint partition labels and reconstructs full sets |
| RNA-seq QC | `plot_qc.py` | Picard base composition; coverage curves need a real coverage table |
| Heatmap / network | dedicated implementation | Needs matrix, annotation, normalization and ordering; never reverse-engineer values from PDF |
| Single-pathway GSEA profile | `plot_special.py gsea-profile` | Requires actual running ES, hits and ranked metric; not reconstructed from NES |

Do not treat genes as independent biological replicates in a t test. Pathway FDR belongs to the enrichment result; lead-gene fold changes belong to the DE table. See `statistics-in-figures.md` and `data-preparation.md` before adding inferential labels.
