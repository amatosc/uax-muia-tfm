"""Formato común de los notebooks: figuras y números en castellano de España y tablas Markdown para Quarto."""

from __future__ import annotations

import locale
import tomllib
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from cycler import cycler
from IPython.display import Markdown
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib_inline.backend_inline import set_matplotlib_formats

# Sistema de diseño de las figuras ([figures] de config/settings.toml).
EXPERIMENTS = Path(__file__).parents[1]
FIGURES = tomllib.loads((EXPERIMENTS / "config" / "settings.toml").read_text())["figures"]
COLORS = FIGURES["colors"]


def setup_plots():
    """Estilo de las figuras: PNG y PDF vectorial, coma decimal en los ejes, tamaño de la caja de texto del PDF y los
    colores y la letra del sistema de diseño, con sus colormaps secuencial («alex-seq») y divergente («alex-div»)."""
    set_matplotlib_formats("png", "pdf")

    # La letra viene con el repositorio, no del sistema.
    for file in FIGURES["font-files"]:
        font_manager.fontManager.addfont(EXPERIMENTS / file)

    for name, colors in {
        "alex-seq": FIGURES["seq"],
        "alex-div": [COLORS["clay"], COLORS["paper-100"], COLORS["fir"]],
    }.items():
        if name not in mpl.colormaps:
            mpl.colormaps.register(LinearSegmentedColormap.from_list(name, colors))

    # Si el locale no existe se mantiene el punto decimal.
    try:
        locale.setlocale(locale.LC_NUMERIC, "es_ES.UTF-8")
        plt.rcParams["axes.formatter.use_locale"] = True
    except locale.Error:
        pass

    plt.rcParams.update(
        {
            "figure.figsize": (6.3, 3.2),  # ancho de la caja de texto del PDF, en pulgadas
            "figure.dpi": 110,
            "font.size": 9,
            # DejaVu Sans, solo para los pocos glifos que Roboto no tiene (→); las fórmulas, también en Roboto.
            "font.family": [FIGURES["font"], "DejaVu Sans"],
            "mathtext.fontset": "custom",
            "mathtext.rm": FIGURES["font"],
            "mathtext.it": f"{FIGURES['font']}:italic",
            "mathtext.bf": f"{FIGURES['font']}:bold",
            "mathtext.sf": FIGURES["font"],
            "mathtext.cal": FIGURES["font"],  # el cursive por defecto avisa en cada figura si no está instalado
            "axes.titlesize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.prop_cycle": cycler(color=FIGURES["chart"]),
            # Panel paper-200, cuadrícula en line, ejes en ink-muted y texto en ink.
            "figure.facecolor": COLORS["paper-200"],
            "axes.facecolor": COLORS["paper-200"],
            "savefig.facecolor": COLORS["paper-200"],
            "axes.edgecolor": COLORS["ink-muted"],
            "axes.labelcolor": COLORS["ink"],
            "axes.titlecolor": COLORS["ink"],
            "xtick.color": COLORS["ink-muted"],
            "ytick.color": COLORS["ink-muted"],
            "xtick.labelcolor": COLORS["ink"],
            "ytick.labelcolor": COLORS["ink"],
            "text.color": COLORS["ink"],
            "grid.color": COLORS["line"],
            "grid.alpha": 1,
            "legend.frameon": False,
        }
    )


def num(x, decimals=2):
    """Número con punto de miles, coma decimal y signo menos tipográfico. Un valor que redondea a cero sale sin signo
    («0,000» y no «−0,000»)."""
    if pd.isna(x):
        return "—"
    x = round(float(x), decimals) + 0.0  # + 0.0 convierte el −0.0 del redondeo en 0.0
    return f"{x:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")


def pct(x, decimals=1):
    """Porcentaje con coma decimal."""
    return "—" if pd.isna(x) else f"{num(x, decimals)} %"


def md_table(df, align=None):
    """Tabla Markdown (pipe table) para Quarto; las celdas ya llegan formateadas como texto."""
    align = align or ["left"] + ["right"] * (df.shape[1] - 1)
    return Markdown(df.to_markdown(index=False, colalign=align, disable_numparse=True))
