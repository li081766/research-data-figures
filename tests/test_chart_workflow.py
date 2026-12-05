import json
import sys
from pathlib import Path

import pandas as pd
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from chart_catalog import charts, get_chart  # noqa: E402
from chart_runtime import ChartDataError, render_chart  # noqa: E402
from nature_style import json_default, resolve_size  # noqa: E402
from validate_gallery import validate  # noqa: E402


def test_catalog_is_complete_and_unique():
    items = charts()
    assert len(items) == 216
    assert [x.chart_id for x in items] == [f"{i:03d}" for i in range(1, 217)]
    assert len({x.name for x in items}) == 216
    assert all(x.description and x.contract and x.entry_module for x in items)
    assert get_chart("46").slug == "comparison_raincloud"


def test_adaptive_sizes():
    assert resolve_size("single").width_mm >= 89
    assert resolve_size("single").width_mm <= 105
    assert resolve_size("single", venue="nature").width_mm == 89
    many = resolve_size("auto", n_items=24, long_labels=True)
    assert many.height_mm > resolve_size("auto", n_items=4).height_mm
    facet = resolve_size("auto", n_cols=3, n_rows=2)
    assert facet.width_mm == 183 and facet.height_mm >= 100
    with pytest.raises(ValueError):
        resolve_size("square")


def test_browse_taxonomy_and_generated_readme_gallery():
    from build_gallery_index import COLLECTIONS
    assigned = [i for config in COLLECTIONS.values() for i in config["ids"]]
    assert len(COLLECTIONS) == 17
    assert sorted(assigned) == list(range(1, 217))
    assert len(set(assigned)) == 216
    for readme in [Path(__file__).parents[1] / "README.md",
                   Path(__file__).parents[1] / "README.zh-CN.md"]:
        text = readme.read_text(encoding="utf-8")
        assert text.count("<details>") == 17
        assert text.count('width="250"') == 216
        assert "plotly.html" in text
        assert "## What is included" in text or "## 包含内容" in text


def test_semantic_aspect_and_balanced_single_panel(tmp_path):
    from nature_style import _main_axes

    lag = render_chart("060", None, output_dir=tmp_path / "lag")
    manifest = lag["manifest"]
    assert 76 <= manifest["size"]["width_mm"] <= 105
    assert manifest["size"]["width_mm"] / manifest["size"]["height_mm"] < 1.5
    # The delivered PNG is portrait-ish/square, not a letterboxed 120x62 strip.
    from PIL import Image
    with Image.open(Path(lag["prefix"]).with_suffix(".png")) as image:
        assert abs(image.width / image.height -
                   manifest["size"]["width_mm"] / manifest["size"]["height_mm"]) < .02

    multi = render_chart("210", None, output_dir=tmp_path / "multi")
    assert multi["manifest"]["size"]["width_mm"] == 183


@pytest.mark.parametrize("chart_id,frame,mapping", [
    ("053", pd.DataFrame({"treatment": ["A"] * 12 + ["B"] * 12,
                         "response": [1, 2, 3, 4] * 6}),
     {"group": "treatment", "value": "response"}),
    ("091", pd.DataFrame({"sample": [f"S{i}" for i in range(6)],
                          "A": range(6), "B": range(6, 12), "C": range(12, 18)}), {}),
    ("122", pd.DataFrame({"pathway": [f"P{i}" for i in range(5)],
                          "hr": [1.1, 1.4, .8, 1.8, 1.2],
                          "lo": [.8, 1.0, .6, 1.2, .9],
                          "hi": [1.5, 1.9, 1.1, 2.7, 1.6]}),
     {"label": "pathway", "estimate": "hr", "low": "lo", "high": "hi"}),
])
def test_real_data_delivery(tmp_path, chart_id, frame, mapping):
    data = tmp_path / "input.tsv"
    frame.to_csv(data, sep="\t", index=False)
    result = render_chart(chart_id, data, mapping=mapping, output_dir=tmp_path / "out")
    prefix = Path(result["prefix"])
    for suffix in [".pdf", ".svg", ".png", ".source.tsv", ".xlsx", ".py", ".manifest.json"]:
        assert prefix.with_suffix(suffix).is_file(), suffix
    excel = pd.read_excel(prefix.with_suffix(".xlsx"), sheet_name=None)
    assert {"plotted_data", "input_data", "data_dictionary", "figure_metadata"} <= set(excel)
    assert len(excel["plotted_data"]) == len(result["source"])
    manifest = json.loads(prefix.with_suffix(".manifest.json").read_text())
    assert manifest["chart_id"] == chart_id
    assert manifest["size"]["width_mm"] > 0
    compile(prefix.with_suffix(".py").read_text(), str(prefix.with_suffix(".py")), "exec")


def test_missing_column_does_not_drop_rows(tmp_path):
    frame = pd.DataFrame({"wrong": [1, 2, 3]})
    with pytest.raises(ChartDataError, match="group"):
        render_chart("046", frame, output_dir=tmp_path)
    assert not list(tmp_path.glob("*.pdf"))


def test_survival_and_paired_inputs(tmp_path):
    survival = pd.DataFrame({"time": [1, 2, 3, 4, 5, 6, 7, 8] * 2,
                             "event": [1, 0, 1, 1, 0, 1, 0, 1] * 2,
                             "group": ["A"] * 8 + ["B"] * 8})
    result = render_chart("136", survival, output_dir=tmp_path / "survival")
    assert len(result["source"]) >= 16
    paired = pd.DataFrame({"id": range(10), "before": range(10),
                           "after": [x + 1 for x in range(10)]})
    result = render_chart("054", paired, output_dir=tmp_path / "paired")
    assert len(result["source"]) == 10


def test_composite_missing_ci_columns_is_clear(tmp_path):
    frame = pd.DataFrame({"label": ["Study A"]})
    with pytest.raises(ValueError, match="estimate, low, high"):
        render_chart("216", frame, output_dir=tmp_path)


def test_unknown_chart_is_clear():
    with pytest.raises(KeyError, match="Unknown chart"):
        get_chart("999")


def test_numpy_statistics_are_json_serializable():
    import json
    import numpy as np
    value = {"flag": np.bool_(True), "n": np.int64(3), "values": np.array([1, 2])}
    encoded = json.dumps(value, default=json_default)
    assert '"flag": true' in encoded and '"n": 3' in encoded


def test_gallery_validator_detects_missing_artifact(tmp_path):
    gallery = tmp_path / "gallery"
    gallery.mkdir()
    result = validate(tmp_path, ids={"001"}, check_pdf=False)
    assert not result["pass"]
    assert any("01_distribution_histogram" in error for error in result["errors"])


def test_portable_manifest_has_no_absolute_input(tmp_path):
    frame = pd.DataFrame({"group": ["A", "A", "B", "B"], "value": [1, 2, 3, 4]})
    result = render_chart("053", frame, output_dir=tmp_path)
    manifest = json.loads(Path(result["prefix"]).with_suffix(".manifest.json").read_text())
    assert all(not item["path"].startswith("/") for item in manifest["inputs"])
