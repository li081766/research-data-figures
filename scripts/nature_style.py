"""Shared Nature-format plotting/export helpers.

All dimensions are physical millimetres. PDF text remains real text with
embedded TrueType fonts; never convert labels to paths/outlines.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

MM = 1 / 25.4
SINGLE_MM = 89.0  # Nature column; use STANDARD_SINGLE_MM outside that venue.
STANDARD_SINGLE_MM = 120.0
DOUBLE_MM = 183.0
FULL_HEIGHT_MM = 247.0
MAX_TEXT_HEIGHT_MM = 170.0  # usual main-figure depth reserved for legend

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "PingFang SC", "Noto Sans CJK SC", "DejaVu Sans"],
    "font.size": 8,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "legend.title_fontsize": 10,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "xtick.major.size": 2.2,
    "ytick.major.size": 2.2,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.unicode_minus": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "pdf.use14corefonts": False,
    "svg.fonttype": "none",
    "text.usetex": False,
    "mathtext.fontset": "stixsans",
    "savefig.facecolor": "white",
    "savefig.edgecolor": "white",
    "figure.facecolor": "white",
    "legend.frameon": False,
})

# Semantic palette registry adapted from the user's general palette library.
from palettes import NATURE, group_color  # noqa: F401
PALETTE = {
    "blue": "#4477BB",
    "light_blue": "#88CCEE",
    "orange": "#DD7733",
    "gold": "#CC8833",
    "green": "#009988",
    "purple": "#AA66CC",
    "red": "#BB5544",
    "grey": "#556677",
    "light_grey": "#D8DDE3",
    "ink": "#20242A",
}
GROUP_COLORS = NATURE
TISSUE_COLORS = {
    "brain": "#D97777", "heart": "#D99A5B", "lung": "#7BAE87",
    "spleen": "#739FC4", "thymus": "#9A83BA", "liver": "#C2A35D",
    "intestine": "#5FA8A0", "colon": "#6C8EBF", "kidney": "#8B78A6",
    "testis": "#4FA3B8", "blood": "#D78355", "stomach": "#78A66F",
}


@dataclass
class SizeSpec:
    width_mm: float
    height_mm: float
    mode: str

    @property
    def figsize(self) -> tuple[float, float]:
        return self.width_mm * MM, self.height_mm * MM


def resolve_size(mode: str = "auto", *, n_items: int = 6, n_sources: int = 1,
                 long_labels: bool = False, height_mm: float | None = None,
                 row_mm: float = 5.0, n_rows: int = 1, n_cols: int = 1,
                 has_colorbar: bool = False, legend_items: int = 0,
                 venue: str = "standard", min_height_mm: float = 58.0) -> SizeSpec:
    """Choose physical canvas from content density.

    ``standard`` uses 120 mm for one panel; ``nature`` retains the 89 mm column.
    Explicit ``height_mm`` is a user override and is never silently cropped.
    ``full`` means a 183 x 247 mm page, not automatic full height for every tall
    chart; tall categorical figures may instead keep a narrower canvas.
    """
    mode = mode.lower()
    venue = venue.lower()
    if mode not in {"auto", "single", "double", "full"}:
        raise ValueError("size must be auto, single, double or full")
    if venue not in {"standard", "nature"}:
        raise ValueError("venue must be standard or nature")
    single_w = SINGLE_MM if venue == "nature" else STANDARD_SINGLE_MM
    label_mm = 10.0 if long_labels else 0.0
    colorbar_mm = 12.0 if has_colorbar else 0.0
    legend_mm = min(24.0, 5.0 * (1 + legend_items // 4)) if legend_items else 0.0
    panel_rows = max(1, n_rows)
    panel_cols = max(1, n_cols)
    row_height = 50.0 if panel_rows > 1 else 34.0
    estimated_h = (height_mm or max(min_height_mm,
                   row_height * panel_rows + n_items * row_mm / max(1, panel_cols)
                   + label_mm + colorbar_mm + legend_mm))
    wide = (n_sources >= 3 or panel_cols >= 2 or
            (long_labels and n_sources > 1) or
            (n_items <= 4 and n_sources >= 3))
    if mode == "auto":
        if estimated_h > FULL_HEIGHT_MM:
            mode = "full"
        elif wide:
            mode = "double"
        else:
            mode = "single"
    if mode == "single":
        h = height_mm or min(FULL_HEIGHT_MM, max(min_height_mm, estimated_h))
        return SizeSpec(single_w, h, "single")
    if mode == "double":
        h = height_mm or min(FULL_HEIGHT_MM, max(60.0, estimated_h))
        return SizeSpec(DOUBLE_MM, h, "double")
    return SizeSpec(DOUBLE_MM, height_mm or FULL_HEIGHT_MM, "full")


def new_axes(size: SizeSpec, *, nrows=1, ncols=1, **gridspec_kw):
    fig, axes = plt.subplots(nrows, ncols, figsize=size.figsize, constrained_layout=True,
                             gridspec_kw=gridspec_kw or None)
    return fig, axes


# Full frame for coordinate-plane graphics; open axes for statistical plots;
# no coordinate frame for diagrams, images and node/set layouts.
FRAME_RULES = {
    "full": {
        "scatter", "regression", "pca", "ordination", "volcano", "roc", "pr",
        "calibration", "response_surface", "contour", "spatial_scatter", "qq",
        "ternary", "survival", "kaplan_meier",
    },
    "open": {
        "histogram", "density", "ecdf", "box", "violin", "jitter", "paired",
        "bar", "stacked_bar", "lollipop", "forest", "line", "dose_response",
        "time_series", "spectra", "ranking", "counts", "enrichment", "heatmap",
        "genomic_track", "proportion",
    },
    "none": {
        "network", "tree", "map", "image", "microscopy", "venn", "upset_matrix",
        "workflow", "schematic", "sankey", "polar", "radar",
    },
}


def frame_for_kind(kind: str | None) -> str:
    if not kind:
        return "open"
    key = kind.lower()
    for mode, kinds in FRAME_RULES.items():
        if key in kinds or any(token in key for token in kinds if token in key):
            return mode
    return "open"


def apply_frame(ax, mode: str = "open"):
    """full = all four spines; open = left/bottom only; none = no spines."""
    if mode not in {"full", "open", "none"}:
        raise ValueError("frame mode must be full, open or none")
    visible = {"full": {"top", "right", "left", "bottom"},
               "open": {"left", "bottom"}, "none": set()}[mode]
    for side in ["top", "right", "left", "bottom"]:
        if side not in ax.spines:
            continue  # polar and other non-cartesian axes have different spines
        spine = ax.spines[side]
        spine.set_visible(side in visible)
        spine.set_linewidth(0.6)
        spine.set_color("#33383F")
    if mode == "none":
        # No axis line/tick marks; categorical labels may still be meaningful.
        ax.tick_params(axis="both", which="both", length=0)
    return mode


def apply_typography(ax):
    """Enforce the user's 8/10/12 pt hierarchy on primary text roles."""
    ax.tick_params(axis="both", which="major", labelsize=8)
    ax.tick_params(axis="both", which="minor", labelsize=8)
    ax.xaxis.label.set_size(10)
    ax.yaxis.label.set_size(10)
    ax.title.set_size(12)
    legends = []
    if hasattr(ax, "get_legend") and ax.get_legend() is not None:
        legends.append(ax.get_legend())
    for legend in legends:
        for text in legend.get_texts():
            text.set_fontsize(8)
        if legend.get_title():
            legend.get_title().set_fontsize(10)


def style_axis(ax, *, grid: str | None = None, kind: str | None = None,
               frame: str | None = None):
    apply_frame(ax, frame or frame_for_kind(kind))
    apply_typography(ax)
    ax.tick_params(colors="#33383F")
    for label in [ax.xaxis.label, ax.yaxis.label, ax.title]:
        label.set_color("#20242A")
    if grid in {"x", "y", "both"}:
        ax.grid(axis=grid, color="#E6E9ED", linewidth=0.45, zorder=0)
        ax.set_axisbelow(True)


def read_table(path: str | Path, **kwargs) -> pd.DataFrame:
    """Read TSV/CSV even when an upstream file is named .xls."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    if path.suffix.lower() in {".xlsx", ".xlsm"}:
        return pd.read_excel(path, **kwargs)
    sep = kwargs.pop("sep", None)
    if sep is None:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            first_line = fh.readline()
        # Count delimiters in the header; .tsv/.xls names do not guarantee tabs.
        sep = max(["\t", ",", ";"], key=lambda candidate: first_line.count(candidate))
        if first_line.count(sep) == 0:
            sep = "\t"
    try:
        return pd.read_csv(path, sep=sep, **kwargs)
    except pd.errors.ParserError:
        return pd.read_csv(path, sep=None, engine="python", **kwargs)


def portable_path(path: str | Path) -> str:
    """Return a repository-relative label without local user directories."""
    path = Path(path)
    try:
        root = Path(__file__).resolve().parents[1]
        return path.resolve().relative_to(root).as_posix()
    except (OSError, ValueError):
        return path.name


def sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def audit_pdf(path: str | Path, min_pt: float = 5.0,
              required_text: Iterable[str] = ()) -> dict:
    """Check real text, glyph sizes and font embedding using PDF geometry."""
    import pymupdf
    path = Path(path)
    doc = pymupdf.open(path)
    texts, sizes, fonts = [], [], []
    for page in doc:
        texts.append(page.get_text("text"))
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    if span.get("text", "").strip():
                        sizes.append(float(span["size"]))
        for font in page.get_fonts(full=True):
            fonts.append({"xref": font[0], "ext": font[1], "type": font[2],
                          "basefont": font[3], "embedded": font[1].lower() != "n/a"})
    all_text = "\n".join(texts)
    normalized_text = re.sub(r"\s+", " ", all_text)
    missing = [s for s in required_text if s and
               re.sub(r"\s+", " ", str(s)) not in normalized_text]
    small = sorted({round(s, 2) for s in sizes if s + 0.05 < min_pt})
    embedded = all(f["ext"].lower() in {"ttf", "cid", "otf"} for f in fonts if f["type"] != "Type0")
    result = {
        "pdf": portable_path(path), "pages": len(doc), "text_characters": len(all_text),
        "minimum_glyph_pt": round(min(sizes), 3) if sizes else None,
        "small_glyph_sizes_pt": small, "required_text_missing": missing,
        "fonts": fonts, "non_outlined_text": len(all_text.strip()) > 0,
        "font_embedding_check": embedded,
        "pass": len(doc) == 1 and not missing and not small and len(all_text.strip()) > 0,
    }
    doc.close()
    return result


def _excel_safe(frame: pd.DataFrame) -> pd.DataFrame:
    """Convert Python containers to editable cell text for Excel."""
    out = frame.copy()
    out.columns = [str(c) for c in out.columns]
    for col in out.columns:
        if out[col].map(lambda v: isinstance(v, (tuple, list, dict, set))).any():
            out[col] = out[col].map(
                lambda v: ";".join(map(str, v)) if isinstance(v, (tuple, list, set))
                else json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v)
    return out


def json_default(value):
    """JSON fallback for NumPy scalars/arrays and other analysis objects."""
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (set, tuple)):
        return list(value)
    return str(value)


def write_excel(path: str | Path, source_data: pd.DataFrame, *,
                data_dictionary: pd.DataFrame | None = None,
                figure_metadata: dict | None = None,
                input_data: pd.DataFrame | None = None) -> Path:
    """Write plotted data, original input, definitions and metadata to XLSX."""
    path = Path(path)
    plotted = _excel_safe(source_data)
    original = _excel_safe(input_data) if input_data is not None else plotted
    if data_dictionary is None:
        data_dictionary = pd.DataFrame({
            "column": plotted.columns,
            "dtype": [str(plotted[c].dtype) for c in plotted.columns],
            "description": ["Values actually used by the plot"] * len(plotted.columns),
        })
    rows = []
    for key, value in (figure_metadata or {}).items():
        if isinstance(value, (dict, list, tuple)):
            value = json.dumps(value, ensure_ascii=False, default=json_default)
        rows.append({"item": str(key), "value": value})
    metadata = pd.DataFrame(rows, columns=["item", "value"])
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        plotted.to_excel(writer, sheet_name="plotted_data", index=False)
        original.to_excel(writer, sheet_name="input_data", index=False)
        data_dictionary.to_excel(writer, sheet_name="data_dictionary", index=False)
        metadata.to_excel(writer, sheet_name="figure_metadata", index=False)
        for sheet_name, frame in [("plotted_data", plotted), ("input_data", original),
                                  ("data_dictionary", data_dictionary),
                                  ("figure_metadata", metadata)]:
            ws = writer.sheets[sheet_name]
            ws.freeze_panes = "A2"
            if len(frame.columns):
                ws.auto_filter.ref = ws.dimensions
            for idx, col in enumerate(frame.columns, start=1):
                values = frame[col].astype(str).head(250)
                width = min(48, max(10, len(str(col)) + 2,
                                     int(values.map(len).max() if len(values) else 0) + 2))
                ws.column_dimensions[ws.cell(1, idx).column_letter].width = width
    return path


def save_figure(fig, out_prefix: str | Path, size: SizeSpec, *,
                source_data: pd.DataFrame | None = None,
                inputs: Sequence[str | Path] = (),
                filters: dict | None = None,
                required_text: Iterable[str] = (),
                dpi: int = 600, align_panels: bool = False,
                excel: bool = True, code: str | Path | None = None,
                data_dictionary: pd.DataFrame | None = None,
                caption: str | None = None,
                statistics: dict | None = None,
                chart_id: str | None = None,
                input_data: pd.DataFrame | None = None,
                input_is_plotted_source: bool = False) -> dict:
    """Save exact-size PDF/SVG/PNG, XLSX, source table, code and manifest.

    Legacy DEMO generators often have one table that is both input and plotted
    source. Set ``input_is_plotted_source=True`` for that case; real analyses
    should pass the actual pre-plotting input separately when it differs.
    """
    out_prefix = Path(out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    # Enforce the 8/10/12 hierarchy after all titles and legends are created.
    for axes in fig.axes:
        apply_typography(axes)
        # Colorbar axes share the 8 pt tick / 10 pt title contract.
        if getattr(axes, "get_ylabel", None) and axes.get_ylabel():
            axes.yaxis.label.set_size(10)
    fig.canvas.draw()
    candidates = [out_prefix.parent.parent / "qa", out_prefix.parent / "qa"]
    qa_dir = next((q for q in candidates if q.parent.name == "nature_optimized"), out_prefix.parent / "qa")
    qa_dir.mkdir(parents=True, exist_ok=True)
    alignment_report = "not requested"
    if align_panels:
        try:
            from audit_panel_alignment import require_matplotlib_panel_alignment
        except ImportError:
            alignment_report = "skipped: optional audit_panel_alignment unavailable"
        else:
            require_matplotlib_panel_alignment(
                fig, json_out=qa_dir / f"{out_prefix.name}.alignment.json",
                overlay_svg=qa_dir / f"{out_prefix.name}.alignment.svg",
                tolerance_pt=1.5, gutter_tolerance_pt=1.5,
                require_panel_labels=False, strict=True)
            alignment_report = str(qa_dir / f"{out_prefix.name}.alignment.json")
    pdf_path = out_prefix.with_suffix(".pdf")
    svg_path = out_prefix.with_suffix(".svg")
    png_path = out_prefix.with_suffix(".png")
    fig.savefig(pdf_path, format="pdf", facecolor="white")
    fig.savefig(svg_path, format="svg", facecolor="white")
    fig.savefig(png_path, format="png", dpi=dpi, facecolor="white")
    import matplotlib.pyplot as plt
    plt.close(fig)
    if source_data is not None:
        source_data.to_csv(out_prefix.with_suffix(".source.tsv"), sep="\t", index=False)
        if input_data is not None:
            _excel_safe(input_data).to_csv(
                out_prefix.with_suffix(".input.tsv"), sep="\t", index=False)
        if excel:
            write_excel(out_prefix.with_suffix(".xlsx"), source_data,
                        data_dictionary=data_dictionary,
                        input_data=input_data if input_data is not None or
                        input_is_plotted_source else None,
                        figure_metadata={"chart_id": chart_id or "",
                                         "caption": caption or "",
                                         "statistics": statistics or {},
                                         "filters": filters or {},
                                         "width_mm": size.width_mm,
                                         "height_mm": size.height_mm,
                                         "png_dpi": dpi})
    if code is not None:
        code_path = Path(code)
        if code_path.resolve() != out_prefix.with_suffix(".py").resolve():
            out_prefix.with_suffix(".py").write_text(
                code_path.read_text(encoding="utf-8"), encoding="utf-8")
    audit = audit_pdf(pdf_path, required_text=required_text)
    manifest = {
        "chart_id": chart_id,
        "caption": caption,
        "statistics": statistics or {},
        "size": {**asdict(size), "width_in": size.width_mm / 25.4,
                 "height_in": size.height_mm / 25.4},
        "png_dpi": dpi,
        "source_rows": int(len(source_data)) if source_data is not None else 0,
        "input_rows": int(len(input_data)) if input_data is not None else None,
        "inputs": [{"path": portable_path(p), "sha256": sha256(p)} for p in inputs],
        "filters": filters or {},
        "pdf_audit": audit,
        "panel_alignment": alignment_report,
        "artifacts": {suffix: out_prefix.with_suffix(suffix).name for suffix in
                      [".pdf", ".svg", ".png", ".source.tsv", ".xlsx", ".py", ".manifest.json"]},
    }
    out_prefix.with_suffix(".manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, default=json_default), encoding="utf-8")
    (qa_dir / f"{out_prefix.name}.pdf-audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2, default=json_default), encoding="utf-8")
    if not audit["pass"]:
        raise RuntimeError(f"PDF text audit failed: {json.dumps(audit, ensure_ascii=False, default=json_default)[:1500]}")
    return manifest


def safe_log10(values, floor: float = 1e-300):
    arr = np.asarray(values, dtype=float)
    return -np.log10(np.maximum(arr, floor))


def parse_intersection_file(path: str | Path) -> pd.DataFrame:
    """Parse old 'BC and SPF: N, [genes]' intersection text into long format."""
    rows = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.search(r"\[.*\]", line)
        if not match or ":" not in line:
            continue
        label = line.split(":", 1)[0].strip()
        try:
            genes = __import__("ast").literal_eval(match.group(0))
        except (SyntaxError, ValueError):
            continue
        for gene in genes:
            rows.append({"set": label, "gene": str(gene)})
    return pd.DataFrame(rows, columns=["set", "gene"])


def pca_confidence_ellipse(ax, x, y, *, color: str, n_std: float = 2.0,
                           confidence: float = 0.95, alpha: float = 0.14):
    """Add a 2D Gaussian confidence ellipse; skip groups with n < 3."""
    from matplotlib.patches import Ellipse
    from scipy.stats import chi2
    x = np.asarray(x, float); y = np.asarray(y, float)
    if len(x) < 3:
        return False
    cov = np.cov(x, y)
    vals, vecs = np.linalg.eigh(cov)
    vals = np.maximum(vals, 0)
    order = vals.argsort()[::-1]
    vals, vecs = vals[order], vecs[:, order]
    theta = math.degrees(math.atan2(vecs[1, 0], vecs[0, 0]))
    scale = math.sqrt(chi2.ppf(confidence, 2)) if confidence else n_std
    ell = Ellipse((x.mean(), y.mean()), 2 * scale * math.sqrt(vals[0]),
                  2 * scale * math.sqrt(vals[1]), angle=theta,
                  facecolor=color, edgecolor=color, linewidth=0.6,
                  alpha=alpha, zorder=1)
    ax.add_patch(ell)
    return True
