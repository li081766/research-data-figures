"""General scientific palette registry.

Semantic separation is enforced: categorical colors denote unordered groups;
sequential ramps encode magnitude; diverging ramps require a true midpoint.
Data colors must be requested through this module rather than copied into plots.
"""
from __future__ import annotations

import colorsys
from matplotlib.colors import LinearSegmentedColormap, to_hex

NATURE = [
    '#DD7733', '#4477BB', '#88DDBB', '#BB5544', '#556677',
    '#006633', '#0077BB', '#EE7733', '#009988', '#CC3311',
    '#33AA66', '#3399CC', '#FF9944', '#44BBAA', '#DD5544',
    '#117744', '#2255AA', '#CC8833', '#66CC99', '#AA66CC',
]
SCIENCE = [
    '#E3120B', '#00529B', '#F5A623', '#8DC63F', '#6F2C8C',
    '#FF4D4D', '#0077BE', '#FFCC00', '#44AA33', '#9933CC',
    '#D62728', '#1F77B4', '#FF7F0E', '#2CA02C', '#9467BD',
    '#E377C2', '#17BECF', '#BCBD22', '#8C564B', '#7F7F7F',
]
CELL = [
    '#E60000', '#FF6B00', '#9B1B8A', '#0066CC', '#E61A8C',
    '#CC0000', '#FF9933', '#B84D8C', '#3399FF', '#FF66B2',
    '#990033', '#FFCC33', '#660066', '#00A3CC', '#FF4D94',
    '#CC6600', '#4D0099', '#FF8080', '#B366CC', '#005599',
]
PNAS = [
    '#1B365D', '#A6192E', '#4B8B3B', '#8B7E75', '#D4A017',
    '#2C4F7C', '#C44536', '#6FA86B', '#A39A95', '#E6B83E',
    '#1E2C4A', '#8C2E2E', '#3B6E3A', '#6B5E55', '#C9A94E',
    '#4A6B8C', '#B56A5A', '#7CA07C', '#A39A8C', '#D4B87A',
]
SIMPLE = {
    'teal': ['#0F766E', '#14B8A6', '#2DD4BF', '#67E8F9', '#7C3AED'],
    'vivid': ['#B91C1C', '#EA580C', '#CA8A04', '#16A34A', '#2563EB'],
    'classic': ['#1D4ED8', '#2563EB', '#0F766E', '#CA8A04', '#DC2626'],
    'gray': ['#334155', '#475569', '#64748B', '#94A3B8', '#CBD5E1'],
    'pastel': ['#A6CEE3', '#B2DF8A', '#FB9A99', '#FDBF6F', '#CAB2D6',
              '#FB8072', '#BEBADA', '#8DD3C7', '#80B1D3', '#FDB462',
              '#B3DE69', '#FCCDE5', '#FFFF99', '#D9D9D9', '#E31A1C',
              '#1F78B4', '#33A02C', '#FF7F00', '#6A3D9A', '#B15928'],
}
CATEGORICAL = {'nature': NATURE, 'science': SCIENCE, 'cell': CELL, 'pnas': PNAS, **SIMPLE}

DIVERGING = {
    'BrBG': ['#543005', '#8C510A', '#BF812D', '#DFC27D', '#F6E8C3', '#F5F5F5', '#C7EAE5', '#80CDC1', '#35978F', '#01665E'],
    'PiYG': ['#8E0152', '#C51B7D', '#DE77AE', '#F1B6DA', '#FDE0EF', '#F7F7F7', '#E6F5D0', '#B8E186', '#7FBC41', '#276419'],
    'PRGn': ['#40004B', '#762A83', '#9970AB', '#C2A5CF', '#E7D4E8', '#F7F7F7', '#D9F0D3', '#A6DBA0', '#5AAE61', '#1B7837'],
    'PuOr': ['#7F3B08', '#B35806', '#E08214', '#FDB863', '#FEE0B6', '#F7F7F7', '#D8DAEB', '#B2ABD2', '#8073AC', '#542788'],
    'RdBu': ['#67001F', '#B2182B', '#D6604D', '#F4A582', '#FDDBC7', '#F7F7F7', '#D1E5F0', '#92C5DE', '#4393C3', '#2166AC'],
    'RdGy': ['#67001F', '#B2182B', '#D6604D', '#F4A582', '#FDDBC7', '#FFFFFF', '#E0E0E0', '#BABABA', '#878787', '#4D4D4D'],
    'RdYlBu': ['#A50026', '#D73027', '#F46D43', '#FDAE61', '#FEE090', '#FFFFBF', '#E0F3F8', '#ABD9E9', '#74ADD1', '#313695'],
    'RdYlGn': ['#A50026', '#D73027', '#F46D43', '#FDAE61', '#FEE08B', '#FFFFBF', '#D9EF8B', '#A6D96A', '#66BD63', '#1A9850'],
    'Spectral': ['#9E0142', '#D53E4F', '#F46D43', '#FDAE61', '#FEE08B', '#FFFFBF', '#E6F598', '#ABDDA4', '#66C2A5', '#3288BD'],
}
SEQUENTIAL = {
    'viridis': ['#440154', '#482878', '#3E4989', '#31688E', '#26828E', '#1F9E89', '#35B779', '#6ECE58', '#B5DE2B', '#FDE725'],
    'magma': ['#000004', '#180F3D', '#440F76', '#721F81', '#9E2F7F', '#CD4071', '#F1605D', '#FD9668', '#FECA8D', '#FCFDBF'],
    'cividis': ['#00224E', '#123570', '#3B496C', '#575D6D', '#707173', '#8A8678', '#A59C74', '#C3B369', '#E1CC55', '#FEE838'],
    'blues': ['#F7FBFF', '#E9F2FA', '#DBE9F6', '#CCE0F1', '#BAD6EB', '#A3CBE3', '#88BEDC', '#6DAED5', '#549ECD', '#3E8DC3', '#2B7AB9', '#1A68AD', '#0E559D', '#094386', '#08306B'],
    'greens': ['#F7FCF5', '#EDF8EA', '#E1F4DC', '#D3EECD', '#C1E6BB', '#ADDEA7', '#97D494', '#80C981', '#66BD70', '#4DAF62', '#38A055', '#268F48', '#157F3B', '#076E2F', '#00441B'],
    'reds': ['#FFF5F0', '#FEEAE1', '#FEDDCF', '#FDCDB9', '#FCBAA1', '#FCA68A', '#FC9273', '#FB7E5E', '#F9694C', '#F4533C', '#EB3D2F', '#DC2A25', '#CB1C1E', '#B71419', '#67000D'],
    'oranges': ['#FFF5EB', '#FEECDA', '#FEE2C6', '#FDD6AE', '#FDC692', '#FDB374', '#FDA057', '#FB8D3D', '#F67825', '#EC6513', '#DE5207', '#C94403', '#AF3903', '#963003', '#7F2704'],
    'purples': ['#FCFBFD', '#F1EFF6', '#E2E1EF', '#CECEE5', '#B6B5D8', '#9E9BC9', '#8782BC', '#7363AC', '#61409B', '#501F8C', '#3F007D'],
    'greys': ['#FFFFFF', '#F1F1F1', '#DEDEDE', '#C6C6C6', '#A7A7A7', '#878787', '#686868', '#474747', '#222222', '#000000'],
    'ylgnbu': ['#FFFFD9', '#EDF8B1', '#C7E9B4', '#7FCDBB', '#41B6C4', '#1D91C0', '#225EA8', '#253494', '#081D58'],
}
SINGLE_HUES = {
    'single_red': (0, 85), 'single_orange': (30, 85), 'single_yellow': (60, 85),
    'single_green': (120, 85), 'single_cyan': (180, 85), 'single_blue': (210, 85),
    'single_purple': (270, 85), 'single_magenta': (330, 85),
    'single_teal': (160, 80), 'single_gray': (0, 10),
}


def _hsl(h, s, light):
    return to_hex(colorsys.hls_to_rgb((h % 360) / 360, light / 100, s / 100)).upper()


for _name, (_h, _s) in SINGLE_HUES.items():
    SEQUENTIAL[_name] = [_hsl(_h, _s, 90 - k * 75 / 9) for k in range(10)]

PALETTES = {**CATEGORICAL, **SEQUENTIAL, **{f'div_{k}': v for k, v in DIVERGING.items()}}
KINDS = ({k: 'categorical' for k in CATEGORICAL} |
         {k: 'sequential' for k in SEQUENTIAL} |
         {f'div_{k}': 'diverging' for k in DIVERGING})
DEFAULT = 'nature'
DEFAULT_RAMP = 'viridis'


def kind_of(name: str) -> str:
    base = str(name).removesuffix('_r')
    if base.startswith('div_') or base in DIVERGING:
        return 'diverging'
    return KINDS.get(base, 'categorical')


def get_palette(name: str | None = None) -> list[str]:
    return list(PALETTES.get(name or DEFAULT, NATURE))


def group_color(index: int, palette: str = DEFAULT) -> str:
    colors = get_palette(palette)
    return colors[int(index) % len(colors)]


def resolve(cfg: dict | None, group: str, index: int = 0, overrides: dict | None = None) -> str:
    if overrides and group in overrides:
        return overrides[group]
    cfg = cfg or {}
    if cfg.get('group_colors') and group in cfg['group_colors']:
        return cfg['group_colors'][group]
    return group_color(index, cfg.get('palette', DEFAULT))


def ramp_of(name: str | None = None):
    raw = str(name or DEFAULT_RAMP)
    reverse = raw.endswith('_r') or raw == 'bwr'
    base = raw[:-2] if reverse and raw.endswith('_r') else raw
    base = base.removeprefix('div_')
    if base == 'bwr':
        base, reverse = 'RdBu', True
    key = next((k for k in list(SEQUENTIAL) + list(DIVERGING)
                if k.lower() == base.lower() or f'div_{k}'.lower() == base.lower()), None)
    if key is None:
        raise KeyError(f'Unknown ramp {name!r}; choose a registered sequential/diverging palette')
    colors = list(SEQUENTIAL[key] if key in SEQUENTIAL else DIVERGING[key])
    if reverse:
        colors.reverse()
    return key, colors


def sample(name: str, n: int) -> list[str]:
    """Resample a continuous ramp or categorical list to n colors."""
    colors = ramp_of(name)[1] if (name.removeprefix('div_') in DIVERGING or
                                 name.removesuffix('_r').removeprefix('div_') in DIVERGING or
                                 name in SEQUENTIAL or name.removesuffix('_r') in SEQUENTIAL) else get_palette(name)
    if n < 2:
        return colors[:1]
    if len(colors) == n:
        return colors
    cmap = LinearSegmentedColormap.from_list('tmp', colors, N=max(256, n))
    return [to_hex(cmap(i / (n - 1))).upper() for i in range(n)]


def cmap(name: str = DEFAULT_RAMP):
    key, colors = ramp_of(name)
    return LinearSegmentedColormap.from_list(name, colors, N=256)
