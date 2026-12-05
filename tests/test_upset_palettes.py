import sys
from pathlib import Path

import pandas as pd

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from palettes import cmap, get_palette, group_color, kind_of  # noqa: E402
from plot_upset import draw_upset, intersections_from_sets, load_intersection_table  # noqa: E402


def test_exact_intersections_and_set_sizes():
    sets = {"A": {"g1", "g2", "g3"}, "B": {"g2", "g3", "g4"}, "C": {"g4"}}
    rows, sizes = intersections_from_sets(sets)
    assert sizes == {"A": 3, "B": 3, "C": 1}
    observed = {(r["sets"], r["count"]) for r in rows}
    assert observed == {(("A",), 1), (("A", "B"), 2), (("B", "C"), 1)}
    assert sum(r["count"] for r in rows) == 4


def test_count_table_disjoint_semantics(tmp_path):
    path = tmp_path / "counts.tsv"
    path.write_text("sets\tcount\nA\t2\nA&B\t3\nB\t1\n", encoding="utf-8")
    (rows, sizes), names = load_intersection_table(path)
    assert sizes == {"A": 5, "B": 4}
    assert {r["sets"]: r["count"] for r in rows}[("A", "B")] == 3


def test_draw_upset_writes_figure_without_demo_claim():
    rows = [{"sets": ("A",), "count": 4, "members": []},
            {"sets": ("A", "B"), "count": 3, "members": []},
            {"sets": ("B",), "count": 2, "members": []}]
    fig, source, meta = draw_upset(rows, {"A": 7, "B": 5}, width_mm=120, height_mm=80)
    texts = [t.get_text() for ax in fig.axes for t in ax.texts]
    assert not any("DEMO" in text for text in texts)
    assert len(source) == 3
    assert meta["intersections_plotted"] == 3


def test_palette_semantics():
    assert kind_of("viridis") == "sequential"
    assert kind_of("div_RdBu") == "diverging"
    assert len(get_palette("nature")) >= 10
    assert group_color(0) == group_color(0)
    assert cmap("viridis") is not None
