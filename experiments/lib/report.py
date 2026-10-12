"""Formato común de los notebooks: figuras y números en castellano de España y tablas Markdown para Quarto."""

from __future__ import annotations

import locale

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import Markdown
from matplotlib_inline.backend_inline import set_matplotlib_formats


def setup_plots():
    """Estilo de las figuras: PNG y PDF vectorial, coma decimal en los ejes y tamaño de la caja de texto del PDF."""
    set_matplotlib_formats("png", "pdf")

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
            "axes.titlesize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.3,
            "legend.frameon": False,
        }
    )


def num(x, decimals=2):
    """Número con punto de miles, coma decimal y signo menos tipográfico."""
    if pd.isna(x):
        return "—"
    return f"{x:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")


def pct(x, decimals=1):
    """Porcentaje con coma decimal."""
    return "—" if pd.isna(x) else f"{num(x, decimals)} %"


def md_table(df, align=None):
    """Tabla Markdown (pipe table) para Quarto; las celdas ya llegan formateadas como texto."""
    align = align or ["left"] + ["right"] * (df.shape[1] - 1)
    return Markdown(df.to_markdown(index=False, colalign=align, disable_numparse=True))
