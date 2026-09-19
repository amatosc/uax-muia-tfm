"""Descarga de histórico OHLCV (yfinance / Alpha Vantage) para los experimentos del TFM."""

from __future__ import annotations

import io
import os
import time
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf
from dotenv import find_dotenv, load_dotenv

ALPHA_VANTAGE_URL = "https://www.alphavantage.co/query"

# Parámetros de descarga por frecuencia y proveedor.
# yf_period es el máximo periodo soportado por Yahoo Finance para ese intervalo;
# av_interval es el interval que espera la API de Alpha Vantage.
FREQUENCIES = {
    "day": {"yf_interval": "1d", "yf_period": "max", "av_interval": None},
    "1h": {"yf_interval": "1h", "yf_period": "730d", "av_interval": "60min"},
    "5m": {"yf_interval": "5m", "yf_period": "60d", "av_interval": "5min"},
    "1m": {"yf_interval": "1m", "yf_period": "7d", "av_interval": "1min"},
}

OHLCV_COLUMNS = ["timestamp", "open", "high", "low", "close", "volume"]

# El free tier de Alpha Vantage rechaza ráfagas de más de ~1 petición/segundo; se
# throttlea aquí de forma centralizada para que ninguna ruta (daily, retry, slices
# intradía) pueda dispararla por accidente.
_ALPHA_VANTAGE_MIN_INTERVAL = 1.2
_last_alpha_vantage_request = 0.0


def _alpha_vantage_get(params: dict) -> requests.Response:
    global _last_alpha_vantage_request
    wait = _ALPHA_VANTAGE_MIN_INTERVAL - (time.monotonic() - _last_alpha_vantage_request)
    if wait > 0:
        time.sleep(wait)
    response = requests.get(ALPHA_VANTAGE_URL, params=params, timeout=30)
    _last_alpha_vantage_request = time.monotonic()
    return response


def load_alpha_vantage_key() -> str:
    """Carga ALPHA_VANTAGE_KEY desde el .env de la raíz del repo."""
    load_dotenv(find_dotenv(usecwd=True))
    api_key = os.environ.get("ALPHA_VANTAGE_KEY")
    if not api_key:
        raise RuntimeError(
            "ALPHA_VANTAGE_KEY no encontrada. Define un fichero .env en la raíz del repo."
        )
    return api_key


def fetch_yfinance(symbol: str, frequency: str) -> pd.DataFrame:
    """Descarga histórico OHLCV de Yahoo Finance para `symbol` a la `frequency` dada."""
    cfg = FREQUENCIES[frequency]
    df = yf.Ticker(symbol).history(interval=cfg["yf_interval"], period=cfg["yf_period"])
    if df.empty:
        return pd.DataFrame(columns=OHLCV_COLUMNS)

    df = df.reset_index()
    timestamp_col = "Date" if "Date" in df.columns else "Datetime"
    df = df.rename(
        columns={
            timestamp_col: "timestamp",
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Volume": "volume",
        }
    )
    return df[OHLCV_COLUMNS]


def _alpha_vantage_daily(symbol: str, api_key: str) -> pd.DataFrame:
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsize": "full",
        "apikey": api_key,
    }
    response = _alpha_vantage_get(params)
    response.raise_for_status()
    payload = response.json()
    series = payload.get("Time Series (Daily)")

    if not series and "premium feature" in payload.get("Information", "").lower():
        # El free tier de Alpha Vantage ya no permite outputsize=full en este endpoint;
        # reintentamos con "compact" (últimas ~100 sesiones) para no dejar la descarga vacía.
        print(
            f"Aviso: {symbol}/day vía Alpha Vantage — 'outputsize=full' requiere plan premium, "
            "usando 'compact' (~100 últimas sesiones)."
        )
        params["outputsize"] = "compact"
        response = _alpha_vantage_get(params)
        response.raise_for_status()
        payload = response.json()
        series = payload.get("Time Series (Daily)")

    if not series:
        raise RuntimeError(f"Respuesta inesperada de Alpha Vantage para {symbol}: {payload}")

    df = pd.DataFrame.from_dict(series, orient="index")
    df.index.name = "timestamp"
    return df.reset_index().rename(
        columns={
            "1. open": "open",
            "2. high": "high",
            "3. low": "low",
            "4. close": "close",
            "5. volume": "volume",
        }
    )


def _alpha_vantage_intraday(
    symbol: str,
    av_interval: str,
    api_key: str,
    months_back: int = 24,
    request_delay_seconds: float = 13.0,
) -> pd.DataFrame:
    """Descarga histórico intradía iterando el parámetro `month` (YYYY-MM) hacia atrás.

    `TIME_SERIES_INTRADAY_EXTENDED` (basado en `slice=yearNmonthM`) fue retirado por
    Alpha Vantage y fusionado en `TIME_SERIES_INTRADAY` usando el parámetro `month`.
    En el free tier, el histórico intradía (con `month` u `outputsize=full`) suele
    ser un endpoint premium: si la API lo rechaza, se lanza un error claro sugiriendo
    usar 'yfinance' para esta frecuencia en vez de dejar fallar el parseo del CSV.
    """
    today = pd.Timestamp.today()
    months = [(today - pd.DateOffset(months=i)).strftime("%Y-%m") for i in range(months_back)]

    frames = []
    for i, month in enumerate(months):
        params = {
            "function": "TIME_SERIES_INTRADAY",
            "symbol": symbol,
            "interval": av_interval,
            "month": month,
            "outputsize": "full",
            "datatype": "csv",
            "apikey": api_key,
        }
        response = _alpha_vantage_get(params)
        response.raise_for_status()
        text = response.text.strip()
        if text.startswith("{"):
            payload = response.json()
            message = payload.get("Information") or payload.get("Note") or payload.get("Error Message") or text
            raise RuntimeError(
                f"Alpha Vantage no ha devuelto datos intradía para {symbol} ({month}): {message}\n"
                "En el free tier, el histórico intradía suele requerir un plan de pago — "
                "usa provider='yfinance' para esta frecuencia."
            )

        month_df = pd.read_csv(io.StringIO(text))
        if month_df.empty:
            break  # no hay más histórico disponible (p.ej. antes de la salida a bolsa)
        frames.append(month_df)
        if i < len(months) - 1:
            time.sleep(request_delay_seconds)

    if not frames:
        raise RuntimeError(f"No se obtuvieron datos intradía de Alpha Vantage para {symbol}")

    df = pd.concat(frames, ignore_index=True)
    if "timestamp" not in df.columns and "time" in df.columns:
        df = df.rename(columns={"time": "timestamp"})
    return df


def fetch_alpha_vantage(symbol: str, frequency: str, api_key: str) -> pd.DataFrame:
    """Descarga histórico OHLCV de Alpha Vantage para `symbol` a la `frequency` dada.

    El free tier de Alpha Vantage limita a 25 llamadas/día y ~1 llamada/segundo: para
    frecuencias intradía esta función puede encadenar hasta 24 llamadas (una por mes de
    los últimos 2 años), con una pausa entre ellas para respetar el rate limit. Muchas
    claves gratuitas no tienen acceso al histórico intradía (endpoint premium); en ese
    caso se lanza un error indicando que se use provider='yfinance' para esa frecuencia.
    """
    cfg = FREQUENCIES[frequency]
    if frequency == "day":
        df = _alpha_vantage_daily(symbol, api_key)
    else:
        df = _alpha_vantage_intraday(symbol, cfg["av_interval"], api_key)

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df[["open", "high", "low", "close"]] = df[["open", "high", "low", "close"]].astype(float)
    df["volume"] = df["volume"].astype("int64")
    return df.sort_values("timestamp").reset_index(drop=True)[OHLCV_COLUMNS]


def save_ohlcv_csv(df: pd.DataFrame, symbol: str, frequency: str, provider: str, output_dir: Path) -> Path:
    """Guarda `df` en `<output_dir>/<symbol>/<frequency>/<symbol>_<frequency>_<provider>.csv`.

    El proveedor forma parte del nombre de fichero para que descargar el mismo
    symbol/frequency desde otro proveedor no sobrescriba silenciosamente los datos.
    """
    target_dir = Path(output_dir) / symbol / frequency
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / f"{symbol}_{frequency}_{provider}.csv"
    df.to_csv(path, index=False)
    return path


def download_history(
    symbol: str,
    frequency: str,
    provider: str,
    output_dir: Path,
    api_key: str | None = None,
) -> Path:
    """Descarga el histórico de `symbol`/`frequency` desde `provider` y lo guarda en CSV."""
    if frequency not in FREQUENCIES:
        raise ValueError(f"Frecuencia no soportada: {frequency!r}. Usa una de {list(FREQUENCIES)}")

    if provider == "yfinance":
        df = fetch_yfinance(symbol, frequency)
    elif provider == "alpha_vantage":
        if not api_key:
            raise ValueError("Se requiere api_key para descargar con Alpha Vantage")
        df = fetch_alpha_vantage(symbol, frequency, api_key)
    else:
        raise ValueError(f"Proveedor no soportado: {provider!r}. Usa 'yfinance' o 'alpha_vantage'")

    if df.empty:
        raise RuntimeError(f"No se han obtenido datos para {symbol}/{frequency} vía {provider}")

    return save_ohlcv_csv(df, symbol, frequency, provider, output_dir)
