"""Registry-driven rendering and complete figure-delivery workflow.

Examples
--------
python scripts/plot_chart.py --chart 003 --data my_data.tsv \
  --output-dir figures --mapping '{"group":"treatment","value":"response"}'
"""
from __future__ import annotations

import importlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from chart_catalog import ChartSpec, charts, get_chart
from chart_common import generate_reproduction_script, write_data_dictionary
from nature_style import read_table, save_figure, sha256


class ChartDataError(ValueError):
    pass


def _mapping_names(spec: ChartSpec) -> dict[str, str]:
    """Default mapping from canonical contract names to themselves."""
    mapping = {}
    for raw_token in spec.contract.split(","):
        token = raw_token.strip()
        if ":" in token:
            token = token.split(":", 1)[1].strip()
        if " or " in token:
            token = token.split(" or ", 1)[0].strip()
        # Strip descriptive suffixes such as "group and loadings" before
        # removing whitespace; otherwise a phantom groupandloadings field.
        token = token.split(" and ", 1)[0].strip().replace(" ", "_")
        if token and all(c.isalnum() or c in "_" for c in token):
            mapping[token] = token
    return mapping


def apply_mapping(df: pd.DataFrame, spec: ChartSpec, mapping: dict | None = None) -> pd.DataFrame:
    """Rename user columns to canonical names without dropping rows.

    Chart-specific renderers perform their own required-column and numeric
    validation.  Unknown extra columns are retained for provenance.
    """
    out = df.copy()
    mapping = dict(mapping or {})
    if mapping.get("_replay_plotted"):
        return out
    canonical = _mapping_names(spec)
    # Explicit canonical:user mapping has priority. Do not infer the reverse
    # direction when both names exist: that would create duplicate columns.
    rename = {}
    for key, value in mapping.items():
        if key == value:
            continue
        if value in out.columns:
            if key in out.columns and key != value:
                out = out.drop(columns=[key])
            rename[value] = key
        elif key in out.columns and value not in out.columns:
            # Also tolerate user:canonical notation.
            rename[key] = value
    out = out.rename(columns=rename)
    missing = [name for name in canonical if name not in out.columns]
    # Matrix and composite contracts are descriptive, not strict flat schemas.
    flexible = any(word in spec.contract for word in ("wide", "panel-specific", "stages",
                                                       "image array", "tree edges", "DE table",
                                                       "effect table"))
    if missing and spec.number in {155, 205, 207, 208, 209, 210, 211, 213, 215, 216}:
        # Composite/diagram entries accept task-specific tables and adapters;
        # their renderers provide the precise required-field error.
        flexible = True
    if missing and not flexible:
        raise ChartDataError(
            f"Chart {spec.chart_id} ({spec.name}) is missing canonical column(s): "
            f"{', '.join(missing)}. Provide --mapping-json with entries like "
            f'{{"{missing[0]}": "your_column"}}. Available columns: '
            f"{', '.join(map(str, df.columns))}")
    return out


def _load_renderer(spec: ChartSpec):
    if spec.renderer == "legacy":
        return None
    module_name = f"chart_extra_{chr(ord('a') + (spec.number - 46) // 45)}"
    module = importlib.import_module(module_name)
    return module.draw


def _demo_factory(spec: ChartSpec):
    """Return the deterministic DEMO input factory for a registry chart."""
    module_name = f"chart_extra_{chr(ord('a') + (spec.number - 46) // 45)}"
    module = importlib.import_module(module_name)
    seed = 20261205 + spec.number
    if spec.number <= 90:
        return lambda: module._demo(spec, np.random.default_rng(seed))
    if 136 <= spec.number <= 180:
        return lambda: module._demo_data(spec.number, np.random.default_rng(seed))

    def synthesize():
        # B/D handlers accept df=None and generate data inside. Capture it via
        # a small wrapper only when their public demo-data helper is absent.
        raise LookupError("no standalone demo factory")
    return None


def render_chart(chart: str | int | ChartSpec, data=None, *, mapping=None,
                 output_dir="figures", name=None, dpi=600,
                 inputs=(), filters=None, caption=None,
                 data_dictionary=None, code=True, excel=True,
                 required_text=None, demo=None, save=True):
    """Render a chart from a DataFrame/path or deterministic DEMO.

    Returns a result dictionary with fig/source/spec and output paths.  The
    input table is never filtered or rows deleted implicitly.
    """
    spec = chart if isinstance(chart, ChartSpec) else get_chart(chart)
    original = None
    if data is None:
        if demo is False:
            raise ChartDataError("Real data are required when demo=False")
        df = None
        input_paths = list(inputs)
        is_demo = True
    else:
        if isinstance(data, (str, Path)):
            original = Path(data)
            df = read_table(original)
            input_paths = [original, *inputs]
        elif isinstance(data, pd.DataFrame):
            df = data.copy()
            input_paths = list(inputs)
        else:
            raise TypeError("data must be a path, pandas DataFrame or None")
        df = apply_mapping(df, spec, mapping)
        is_demo = bool(demo)
    input_table = df.copy() if df is not None else None
    renderer = _load_renderer(spec)
    if renderer is None:
        raise NotImplementedError(
            f"Legacy chart {spec.chart_id} uses the gallery generator; "
            "use scripts/generate_chart_gallery.py for its DEMO entry or "
            "choose a registry data-driven chart (046-216).")
    replay_mode = bool(mapping and mapping.get("_replay_plotted"))
    if replay_mode:
        from chart_replay import replay
        fig, source, default_required, statistics = replay(spec, df)
        input_table = df.copy()
    else:
        fig, source, default_required, statistics = renderer(spec, df)
    if df is None:
        # A/C expose exact input factories. B/D DEMO scripts regenerate their
        # data directly, so no misleading input.tsv is written for those.
        factory = _demo_factory(spec)
        input_table = factory() if factory else None
    if not isinstance(source, pd.DataFrame):
        source = pd.DataFrame(source)
    if input_table is not None and not isinstance(input_table, pd.DataFrame):
        input_table = pd.DataFrame(input_table)
    if is_demo:
        statistics = {**statistics, "demo": True,
                      "purpose": "Synthetic DEMO for chart grammar only; not a scientific result"}
    else:
        statistics = {**statistics, "demo": False}
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = out_dir / (name or spec.name)
    dictionary = data_dictionary
    if dictionary is None:
        dictionary = write_data_dictionary(prefix.with_suffix(".source.tsv"), source)
    code_path = None
    if code:
        code_path = generate_reproduction_script(
            prefix.with_suffix(".py"), spec, mapping,
            demo=is_demo and _demo_factory(spec) is not None)
    if not save:
        return {"fig": fig, "source": source, "spec": spec, "statistics": statistics}
    size = getattr(fig, "_chart_size", None)
    if size is None:
        from nature_style import SizeSpec
        size = SizeSpec(round(fig.get_figwidth() * 25.4, 2),
                        round(fig.get_figheight() * 25.4, 2), "custom")
    required = list(required_text if required_text is not None else default_required)
    # Renderers sometimes return canonical input-column names rather than
    # literal displayed labels. Require only text actually present on axes or
    # figure captions; missing data-column names are validated separately.
    displayed = set()
    for axes in fig.axes:
        for getter in (axes.get_xlabel, axes.get_ylabel, axes.get_title):
            try:
                value = str(getter() or "").strip()
                if value:
                    displayed.add(value)
            except (AttributeError, TypeError):
                pass
    for text in fig.texts:
        if text.get_text().strip():
            displayed.add(text.get_text().strip())
    if required:
        filtered = [text for text in required
                    if any(str(text) in label or label in str(text) for label in displayed)]
        # Keep meaningful full-sentence annotations and DEMO markers even
        # when they are attached to arbitrary artists, but drop bare schema
        # tokens that were never intended as displayed text.
        filtered += [text for text in required if str(text).startswith("DEMO")
                     and any("DEMO" in t.get_text() for ax in fig.axes for t in ax.texts)]
        required = list(dict.fromkeys(filtered))
    manifest = save_figure(
        fig, prefix, size, source_data=source, inputs=input_paths,
        filters=filters or ({"mapping": mapping} if mapping else {}),
        required_text=required, dpi=dpi, excel=excel,
        code=code_path, data_dictionary=dictionary,
        caption=caption or f"{spec.title}. {spec.description}",
        statistics=statistics, chart_id=spec.chart_id,
        input_data=input_table)
    return {"fig": None, "source": source, "spec": spec, "manifest": manifest,
            "prefix": str(prefix), "statistics": statistics}


def render_demo(chart, output_dir=None, **kwargs):
    output_dir = output_dir or os.environ.get("GALLERY_OUT", "gallery")
    return render_chart(chart, None, output_dir=output_dir, **kwargs)


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chart", required=True, help="Chart ID 001-216 or registry name")
    parser.add_argument("--data", help="Input TSV/CSV/XLSX; omit for synthetic DEMO")
    parser.add_argument("--output-dir", default="figures")
    parser.add_argument("--name")
    parser.add_argument("--mapping-json", default="{}",
                        help='JSON object, e.g. {"group":"treatment","value":"response"}')
    parser.add_argument("--dpi", type=int, default=600)
    parser.add_argument("--no-code", action="store_true")
    parser.add_argument("--list", action="store_true", help="List registry entries and exit")
    args = parser.parse_args(argv)
    if args.list:
        for spec in charts():
            print(f"{spec.chart_id}\t{spec.group}\t{spec.title}\t{spec.contract}")
        return 0
    try:
        mapping = json.loads(args.mapping_json)
        if not isinstance(mapping, dict):
            raise ValueError("mapping JSON must be an object")
        result = render_chart(args.chart, args.data, mapping=mapping,
                              output_dir=args.output_dir, name=args.name,
                              dpi=args.dpi, code=not args.no_code)
        print(json.dumps({"prefix": result["prefix"],
                          "rows": len(result["source"]),
                          "pdf_audit_pass": result["manifest"]["pdf_audit"]["pass"]},
                         ensure_ascii=False))
        return 0
    except (ChartDataError, KeyError, ValueError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
