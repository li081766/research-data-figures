"""Standard UpSet plot from sets, memberships or intersection counts.

Layout: intersection bars (top right), set-size bars (bottom left), membership
matrix with connected selected dots (bottom right). All geometry is computed
from set/intersection order; no manual coordinate patches.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import numpy as np
import pandas as pd

from nature_style import (PALETTE, SizeSpec, save_figure, apply_typography,
                          apply_frame)
from palettes import group_color


def intersections_from_sets(sets: dict[str, set], min_count: int = 1,
                            n_sets: int | None = None):
    """Return disjoint observed intersection regions and full set sizes.

    An intersection key is the exact set of memberships, so A-only and A&B do
    not overlap. Zero-count combinations are omitted unless requested through
    a supplied intersection-count table.
    """
    names = list(sets)
    gene_sets = {}
    for name in names:
        for gene in sets[name]:
            gene_sets.setdefault(gene, set()).add(name)
    grouped = {}
    for gene, memberships in gene_sets.items():
        key = tuple(n for n in names if n in memberships)
        grouped.setdefault(key, []).append(gene)
    rows = [{'sets': combo, 'count': len(members), 'members': sorted(members)}
            for combo, members in grouped.items() if len(members) >= min_count]
    rows.sort(key=lambda x: (-x['count'], x['sets']))
    sizes = {n: len(sets[n]) for n in names}
    return rows, sizes


def load_intersection_table(path: str | Path):
    """Read long table with columns set1,set2,... or members/count.

    Accepted forms:
      - one row per gene: columns `gene` and boolean/1/0 set columns;
      - count table: `intersection` such as `A&B`, plus `count`;
      - long membership table: `set,gene`.
    """
    df = pd.read_csv(path, sep=None, engine='python')
    lower = {c.lower(): c for c in df.columns}
    if {'set', 'gene'}.issubset(lower):
        s, g = lower['set'], lower['gene']
        sets = {str(n): set(sub[g].astype(str)) for n, sub in df.groupby(s)}
        return intersections_from_sets(sets), sets
    intersection_col = next((lower[k] for k in ['intersection', 'sets', 'set_combination'] if k in lower), None)
    if intersection_col and 'count' in lower:
        ic, cc = intersection_col, lower['count']
        rows = []
        for _, r in df.iterrows():
            combo = tuple(x.strip() for x in str(r[ic]).replace(',', '&').split('&') if x.strip())
            rows.append({'sets': combo, 'count': int(r[cc]), 'members': []})
        names = sorted({n for r in rows for n in r['sets']})
        sizes = {n: sum(r['count'] for r in rows if n in r['sets']) for n in names}
        rows.sort(key=lambda x: (-x['count'], x['sets']))
        return (rows, sizes), names
    if 'gene' in lower:
        g = lower['gene']
        set_cols = [c for c in df.columns if c != g]
        sets = {}
        for c in set_cols:
            mask = df[c].astype(str).str.lower().isin(['1', 'true', 'yes', 'y'])
            sets[str(c)] = set(df.loc[mask, g].astype(str))
        return intersections_from_sets(sets), sets
    raise ValueError('Unsupported UpSet input; use gene+set columns, set/gene long, or intersection/count')


def draw_upset(rows, sizes, *, max_intersections: int = 15,
               min_count: int = 1, color: str | None = None,
               width_mm: float = 183, height_mm: float | None = None,
               sort_sets: str = 'size', demo: bool = False):
    rows = [r for r in rows if r['count'] >= min_count][:max_intersections]
    if not rows:
        raise ValueError('No intersections remain after filtering')
    names = list(sizes)
    if sort_sets == 'size':
        names = sorted(names, key=lambda n: (-sizes[n], n))
    elif sort_sets != 'input':
        raise ValueError('sort_sets must be size or input')
    n_sets, n_cols = len(names), len(rows)
    height_mm = height_mm or min(247, max(75, 30 + n_sets * 9 + n_cols * 1.2))
    fig = plt.figure(figsize=(width_mm / 25.4, height_mm / 25.4), facecolor='white')
    # Width ratios reserve room for set names and set-size bars. Height ratios
    # separate intersection counts from the membership matrix.
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.25, 3.4],
                  height_ratios=[2.1, max(1.0, n_sets * .55)],
                  left=.10, right=.97, bottom=.10, top=.91,
                  wspace=.08, hspace=.08)
    ax_bar = fig.add_subplot(gs[0, 1])
    ax_size = fig.add_subplot(gs[1, 0])
    ax_mat = fig.add_subplot(gs[1, 1], sharex=ax_bar)
    x = np.arange(n_cols)
    counts = [r['count'] for r in rows]
    c = color or group_color(1)
    ax_bar.bar(x, counts, width=.62, color=c, edgecolor='none', zorder=3)
    for xi, value in zip(x, counts):
        ax_bar.text(xi, value + max(counts) * .045, f'{value:,}', ha='center', va='bottom',
                    fontsize=8, color=PALETTE['ink'])
    ax_bar.set_ylabel('Intersection size', fontsize=10)
    ax_bar.set_ylim(0, max(counts) * 1.20)
    ax_bar.set_xlim(-.65, n_cols - .35)
    ax_bar.tick_params(axis='x', labelbottom=False, length=0)
    apply_frame(ax_bar, 'open')
    ax_bar.grid(False)

    y = np.arange(n_sets)[::-1]
    size_values = [sizes[n] for n in names]
    ax_size.barh(y, [-v for v in size_values], height=.48, color=PALETTE['light_blue'], edgecolor='none')
    for yi, value in zip(y, size_values):
        ax_size.text(-value - max(size_values) * .025, yi, f'{value:,}', ha='right', va='center', fontsize=8)
    ax_size.set_yticks(y, names, fontsize=8)
    ax_size.set_xlabel('Set size', fontsize=10)
    ax_size.set_xlim(-max(size_values) * 1.30, 0)
    ax_size.set_xticks([])
    apply_frame(ax_size, 'none')

    # Alternating row bands make membership across many columns trackable.
    for yi in y:
        if (n_sets - 1 - yi) % 2 == 1:
            ax_mat.axhspan(yi - .48, yi + .48, color='#F5F7F9', zorder=0)
    inactive = '#D9DEE5'
    for xi, row in enumerate(rows):
        members = set(row['sets'])
        ys = [y[names.index(n)] for n in names if n in members]
        if len(ys) > 1:
            ax_mat.plot([xi, xi], [min(ys), max(ys)], color=PALETTE['ink'], lw=1.2, zorder=2)
        for yi, name in zip(y, names):
            active = name in members
            ax_mat.scatter([xi], [yi], s=42 if active else 28,
                           color=PALETTE['ink'] if active else inactive,
                           edgecolors='white' if active else 'none', linewidths=.4, zorder=3)
    ax_mat.set_xlim(-.65, n_cols - .35)
    ax_mat.set_ylim(-.65, n_sets - .35)
    ax_mat.set_xticks(x, [''] * n_cols)
    ax_mat.set_yticks(y, [''] * n_sets)
    ax_mat.tick_params(length=0)
    apply_frame(ax_mat, 'none')
    for ax in [ax_bar, ax_size, ax_mat]:
        apply_typography(ax)
    fig.text(.10, .965, 'UpSet intersection landscape', fontsize=12, color=PALETTE['ink'], va='top')
    if demo:
        fig.text(.10, .925, 'DEMO · synthetic sets',
                 fontsize=8, color=PALETTE['grey'], va='top')
    source = []
    for i, r in enumerate(rows):
        source.append({'intersection_id': i + 1, 'sets': '&'.join(r['sets']), 'count': r['count'],
                       'members': ';'.join(r['members'])})
    return fig, pd.DataFrame(source), {'set_sizes': sizes, 'intersections_plotted': len(rows),
                                       'min_count': min_count, 'sort_sets': sort_sets}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input', help='Gene×set table, set/gene long table, or intersection/count CSV')
    ap.add_argument('output')
    ap.add_argument('--max-intersections', type=int, default=15)
    ap.add_argument('--min-count', type=int, default=1)
    ap.add_argument('--width', type=float, default=183)
    ap.add_argument('--height', type=float)
    ap.add_argument('--sort-sets', choices=['size', 'input'], default='size')
    args = ap.parse_args()
    parsed, sets_or_names = load_intersection_table(args.input)
    if isinstance(sets_or_names, dict) and sets_or_names and isinstance(next(iter(sets_or_names.values())), set):
        sizes = {n: len(v) for n, v in sets_or_names.items()}
    elif isinstance(sets_or_names, dict):
        sizes = sets_or_names
    else:
        # count-table branch returns list of names but parsed already has sizes only via second item;
        # recompute from parsed for this rare tuple shape.
        sizes = {n: sum(r['count'] for r in parsed[0] if n in r['sets']) for n in sets_or_names}
    rows = parsed[0] if isinstance(parsed, tuple) else parsed
    fig, source, filters = draw_upset(rows, sizes, max_intersections=args.max_intersections,
                                     min_count=args.min_count, width_mm=args.width,
                                     height_mm=args.height, sort_sets=args.sort_sets)
    h = fig.get_figheight() * 25.4
    save_figure(fig, args.output, SizeSpec(args.width, h, 'double'), source_data=source,
                inputs=[args.input], filters=filters, required_text=['Intersection size', 'Set size'])
    print('WROTE', args.output)


if __name__ == '__main__':
    main()
