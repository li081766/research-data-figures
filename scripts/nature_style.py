"""Shared Nature-format plotting/export helpers.

All dimensions are physical millimetres. PDF text remains real text with
embedded TrueType fonts; never convert labels to paths/outlines.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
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
STANDARD_SINGLE_MM = 105.0  # Balanced report width; 120 mm rarely improves a panel.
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
                 venue: str = "standard", min_height_mm: float = 58.0,
                 panel_aspect: float | None = None,
                 max_aspect: float | None = None) -> SizeSpec:
    """Choose physical canvas from content density and panel geometry.

    ``standard`` uses 105 mm for one panel; ``nature`` retains the 89 mm column.
    A coordinate panel is normally no wider than ~1.35× its plotting height;
    categorical/time-series panels may be modestly wider.  Explicit
    ``height_mm`` remains a floor, not a value that forces a 183 mm canvas.
    ``full`` means a 183 x 247 mm page, not automatic full height for every tall
    chart; tall categorical figures may instead keep a narrower canvas.

    ``panel_aspect`` is the desired *axes* width/height ratio (1 for same-unit
    coordinates).  ``max_aspect`` caps the overall canvas ratio for ordinary
    single panels.  Both are advisory: labels, legends and multiple panels can
    require extra space.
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
    row_height = 48.0 if panel_rows > 1 else 32.0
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
        width = single_w
        # A short single panel should not become a 105 x 58 mm letterbox.
        # Keep enough room for y tick labels and the axis title; the resulting
        # width is generally 82-105 mm in standard venue.
        if height_mm is None:
            ratio_cap = max_aspect or 1.65
            width = min(width, max(76.0, h * ratio_cap))
        if panel_aspect and panel_rows == panel_cols == 1:
            # Estimate axes chrome (~22 mm left, ~15 mm vertical) so a square
            # data region can be obtained without guessing after layout.
            target_h = max(h, min(150.0, (width - 24.0) / panel_aspect + 17.0))
            if height_mm is None:
                h = target_h
            else:
                width = min(width, max(72.0, panel_aspect * (h - 17.0) + 24.0))
        return SizeSpec(round(width, 2), h, "single")
    if mode == "double":
        h = height_mm or min(FULL_HEIGHT_MM, max(60.0, estimated_h))
        return SizeSpec(DOUBLE_MM, h, "double")
    return SizeSpec(DOUBLE_MM, height_mm or FULL_HEIGHT_MM, "full")


# Charts whose x/y coordinates are the same quantity, the same embedding
# space, or both on a 0-1 probability scale.  IDs are part of the stable
# registry, so this is more reliable than guessing from generic family names.
SQUARE_COORDINATE_IDS = {
    # Probability/rate scales and genuinely shared measurement coordinates.
    15, 16, 17, 29, 37, 44, 59, 60, 85, 124, 125, 126, 127, 157, 180, 192, 193, 194,
    # Distance matrices and confusion matrices have square cells (also enforced
    # by imshow); listed here for adapters that draw them as scatter/tiles.
    93, 94,
}
MATRIX_FAMILIES = {"matrix", "cluster_matrix", "confusion", "distance",
                   "correlation", "dotmatrix"}
WIDE_EXCEPTION_FAMILIES = {
    "workflow", "timeline", "sankey", "parallel_sets", "chord", "circular_links",
    "oncoprint", "segments", "ideogram", "arcs", "tracks", "genomic_track",
    "calendar", "gantt", "composite", "multipanel", "image", "image_roi",
    "missingness", "dendrogram", "tree", "circular_tree", "map", "network",
    "bipartite", "membership", "upset", "survival_risk", "survival_facet",
    "volcano_facet", "embedding_facet", "radar_facet", "facet_xy", "facet_value",
}


def _label_text(ax, axis: str) -> str:
    try:
        return str(getattr(ax, f"get_{axis}label")() or "").strip().lower()
    except Exception:
        return ""


def _same_axis_semantics(xlabel: str, ylabel: str) -> bool:
    """Heuristic for real-data adapters: shared coordinate/embedding meaning."""
    if not xlabel or not ylabel:
        return False
    import re
    strip = lambda s: re.sub(r"\([^)]*\)|\[[^]]*\]", "", s).strip()
    x, y = strip(xlabel), strip(ylabel)
    # Ordination axes (PC1/PC2, UMAP1/2, ...) are different latent variables,
    # not repeated measurements on a shared scale; do not equalize them.
    if "coordinate" in x and "coordinate" in y:
        return True
    if x.startswith("effect") and y.startswith("effect"):
        return True
    if "observed at t" in x and "observed at t" in y:
        return True
    if "quantile" in x and "quantile" in y:
        return True
    if ("channel 1" in x and "channel 2" in y) or ("method 1" in x and "method 2" in y):
        return True
    return False


def _main_axes(fig):
    axes = []
    for ax in fig.axes:
        if ax.get_label() == "<colorbar>":
            continue
        if getattr(ax, "name", "") == "polar":
            continue
        if not hasattr(ax, "get_position"):
            continue
        axes.append(ax)
    return axes


def _square_image_axes(ax) -> bool:
    images = getattr(ax, "images", None) or []
    for image in images:
        try:
            arr = image.get_array()
            if arr is not None and arr.ndim >= 2 and arr.shape[0] == arr.shape[1]:
                return True
        except Exception:
            continue
    return False


def apply_coordinate_aspect(fig, spec) -> None:
    """Equalize same-quantity coordinates and square matrix cells.

    Different-unit regression, time, dose, MA/volcano and genomic plots keep
    automatic aspect.  In multi-panel composites only eligible axes change.
    """
    chart_id = int(getattr(spec, "number", 0) or 0)
    family = getattr(spec, "family", "")
    for ax in _main_axes(fig):
        equal = chart_id in SQUARE_COORDINATE_IDS
        if not equal and family in MATRIX_FAMILIES:
            equal = _square_image_axes(ax)
        if not equal:
            equal = _same_axis_semantics(_label_text(ax, "x"), _label_text(ax, "y"))
        if not equal:
            continue
        try:
            ax.set_aspect("equal", adjustable="box")
        except (ValueError, TypeError):
            continue


def desired_panel_aspect(spec, fig=None) -> float | None:
    """Desired axes-box width/height for a single-main-axis figure."""
    chart_id = int(getattr(spec, "number", 0) or 0)
    family = getattr(spec, "family", "")
    if chart_id in SQUARE_COORDINATE_IDS:
        return 1.0
    if family in {"ordination", "biplot", "embedding"}:
        # Ordination axes are different latent dimensions: preserve a balanced
        # panel, but do not force equal units or a square page.
        return 1.18
    if family in MATRIX_FAMILIES and fig is not None:
        for ax in _main_axes(fig):
            for image in getattr(ax, "images", []) or []:
                try:
                    rows, cols = image.get_array().shape[:2]
                    if rows and cols:
                        return float(np.clip(cols / rows, .65, 1.8))
                except Exception:
                    pass
    if family in WIDE_EXCEPTION_FAMILIES:
        return None
    if family in {"time", "timeseries", "dose", "spectra", "parallel",
                  "acf", "threshold", "gains", "lift", "decision"}:
        return 1.65
    if family in {"forest", "rank", "waterfall", "shap", "enrichment",
                  "likert", "bullets", "bullet"}:
        return 1.45
    if family in {"value_group", "grouped", "ridge", "paired", "slope",
                  "bump", "dumbbell", "stacked", "pareto", "funnel"}:
        return 1.35
    if family in {"xy", "regression", "calibration", "roc", "pr",
                  "prediction_band", "surface"}:
        return 1.2
    # Conceptual and network layouts often need their own geometry.
    if family in {"concept", "diagram", "workflow", "tree", "map", "network"}:
        return None
    return 1.38


def refine_figure_aspect(fig, spec) -> SizeSpec:
    """Apply semantic equal aspect and one conservative width correction.

    Height is set by the chart generator from row count, facets and labels;
    this function never repeatedly resizes or crops vertically.  For a single
    coordinate axis, excess width is trimmed once using the measured axes
    height and label chrome.  Multi-panel figures and wide exceptions keep
    their intended canvas.  ``bbox_inches='tight'`` is never used.
    """
    size = getattr(fig, "_chart_size", None)
    if size is None:
        size = SizeSpec(round(fig.get_figwidth() * 25.4, 2),
                        round(fig.get_figheight() * 25.4, 2), "custom")
    axes = _main_axes(fig)
    if len(axes) != 1:
        apply_coordinate_aspect(fig, spec)
        return size
    ax = axes[0]
    ratio = desired_panel_aspect(spec, fig)
    if ratio is None:
        apply_coordinate_aspect(fig, spec)
        return size
    # Measure ordinary axes chrome BEFORE equal-aspect centering adds symmetric
    # blank bands; otherwise the correction tries to preserve that blank space.
    fig.canvas.draw()
    pos = ax.get_position()
    # A wide outside legend participates in constrained layout.  Shrinking
    # the page can collapse the axes to a slit; keep the generator's width.
    wide_legend = False
    try:
        renderer = fig.canvas.get_renderer()
        legend_artists = list(fig.legends)
        legend_artists += [a.get_legend() for a in fig.axes if a.get_legend() is not None]
        fig_px_w = fig.bbox.width
        for legend in legend_artists:
            if legend is None:
                continue
            if legend.get_window_extent(renderer).width > 0.82 * fig_px_w:
                wide_legend = True
                break
    except Exception:
        pass
    apply_coordinate_aspect(fig, spec)
    if wide_legend:
        return size
    fig_w_mm = fig.get_figwidth() * 25.4
    fig_h_mm = fig.get_figheight() * 25.4
    ax_h_mm = pos.height * fig_h_mm
    if ax_h_mm <= 0:
        return size
    chrome = float(np.clip(fig_w_mm * (1 - pos.width), 20.0, 52.0))
    target_w = ratio * ax_h_mm + chrome
    min_w = 89.0 if os.environ.get("FIGURE_VENUE", "standard").lower() == "nature" else 82.0
    # Dense categorical x axes need horizontal room for rotated sample labels;
    # do not overcorrect these into a narrow column.
    try:
        dense_x = len([t for t in ax.get_xticklabels() if str(t.get_text()).strip()]) > 10
    except Exception:
        dense_x = False
    if dense_x:
        target_w = max(target_w, min(fig_w_mm, 98.0))
    target_w = float(np.clip(target_w, min_w, fig_w_mm))
    original_w_mm = fig_w_mm
    if target_w < fig_w_mm - 2:
        fig.set_size_inches(target_w / 25.4, fig_h_mm / 25.4, forward=False)
        fig.canvas.draw()
        # Safety net: long legends or annotation rows may need the original
        # width.  Never ship a coordinate panel collapsed to a slit.
        check = ax.get_position()
        ax_w_mm = check.width * target_w
        ax_h_actual = check.height * fig_h_mm
        if ax_w_mm < 20 or ax_h_actual < 18:
            target_w = original_w_mm
            fig.set_size_inches(target_w / 25.4, fig_h_mm / 25.4, forward=False)
            fig.canvas.draw()
        size = SizeSpec(round(target_w, 2), round(fig_h_mm, 2), "balanced")
        fig._chart_size = size
    return size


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
    if chart_id:
        try:
            from chart_catalog import get_chart
            size = refine_figure_aspect(fig, get_chart(chart_id))
        except (ImportError, KeyError, ValueError):
            # External/ad-hoc chart IDs still export with their explicit size;
            # label-based equal aspect is applied when possible.
            class _AspectSpec:
                number = 0
                family = ""
                slug = ""
            apply_coordinate_aspect(fig, _AspectSpec())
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
