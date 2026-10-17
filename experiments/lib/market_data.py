"""Carga del histórico de `data/raw/`, común a los notebooks."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def find_files(data_dir, frequency, provider, symbols=None):
    """Devuelve {ticker: ruta} de los CSV disponibles para esa frecuencia y proveedor."""
    files = {p.parent.parent.name: p for p in sorted(Path(data_dir).glob(f"*/{frequency}/*_{frequency}_{provider}.csv"))}
    if symbols is not None:
        missing = sorted(set(symbols) - set(files))
        if missing:
            print(f"Sin datos para: {missing}")
        files = {s: files[s] for s in symbols if s in files}
    return files


def load_ohlcv(path, frequency, end=None):
    """Carga un CSV OHLCV. En diario, la marca de tiempo pasa a la fecha de sesión de Nueva York.

    Con `end`, se descartan las sesiones posteriores antes de quitar duplicados. Devuelve el DataFrame y el número de
    filas duplicadas eliminadas.
    """
    df = pd.read_csv(path)
    # Los CSV guardan la marca en UTC. Todo el universo cotiza en bolsas de EE. UU. (NYSE y NASDAQ), así que
    # la fecha de sesión se toma en la hora de Nueva York. Con valores de otras bolsas habría que usar la zona
    # horaria de cada una (y tener en cuenta que sus sesiones no son simultáneas).
    ts = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert("America/New_York")
    df["timestamp"] = ts.dt.normalize().dt.tz_localize(None) if frequency == "day" else ts
    df = df.set_index("timestamp").sort_index()
    if end is not None:
        df = df.loc[:end]
    duplicated = int(df.index.duplicated(keep="last").sum())
    return df[~df.index.duplicated(keep="last")], duplicated


PRICE_COLUMNS = ["open", "high", "low", "close"]


def valid_prices(df):
    """Filas con todos los precios presentes y positivos."""
    return df[df[PRICE_COLUMNS].notna().all(axis=1) & (df[PRICE_COLUMNS] > 0).all(axis=1)]

