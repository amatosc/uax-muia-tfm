"""Pruebas de lib/periods.py con un calendario y un universo sintéticos."""

import pandas as pd
import pytest

# test_windows se usa como lp.test_windows: con su nombre, pytest lo recogería como una prueba.
from lib import periods as lp
from lib.periods import (
    members_at,
    observation_mask,
    purge,
    study_periods,
    train_windows,
    tuning_windows,
    validation_split,
)

SESSIONS = pd.bdate_range("2020-01-01", periods=40)
TICKERS = {
    "A": [{"start": "2019-01-01", "end": None}],  # siempre en el índice
    "B": [{"start": "2020-01-20", "end": None}],  # entra en la sesión 13
    "C": [{"start": "2019-01-01", "end": "2020-01-15"}],  # sale en la sesión 10
}


def periods():
    # Corte en la sesión 9 (2020-01-13); entrenamiento de 6 sesiones, prueba de 10 y paso de 10.
    return study_periods(SESSIONS, SESSIONS[9], 6, 10, 10)


def test_periodos_encadenan_pruebas_sin_solaparse():
    p = periods()
    assert list(p.index) == [1, 2, 3]
    assert p.loc[1, "inicio_entrenamiento"] == SESSIONS[4]
    assert p.loc[1, "corte"] == SESSIONS[9]
    assert p.loc[1, "inicio_prueba"] == SESSIONS[10]
    assert p.loc[1, "fin_prueba"] == SESSIONS[19]
    assert p.loc[2, "inicio_prueba"] == SESSIONS[20]  # la prueba siguiente empieza tras la anterior
    assert p.loc[3, "sesiones_prueba"] == 10 and p.loc[3, "fin_prueba"] == SESSIONS[39]


def test_ultimo_periodo_recortado_al_final_del_calendario():
    p = study_periods(SESSIONS[:35], SESSIONS[9], 6, 10, 10)
    assert p.loc[3, "fin_prueba"] == SESSIONS[34]
    assert p.loc[3, "sesiones_prueba"] == 5


def test_pertenencia_con_fin_excluido():
    assert members_at(TICKERS, "2020-01-14") == ["A", "C"]
    assert members_at(TICKERS, "2020-01-15") == ["A"]
    assert members_at(TICKERS, "2020-01-20") == ["A", "B"]


def test_division_de_ajuste_cubre_el_entrenamiento():
    train, validation = tuning_windows(SESSIONS, periods(), 1, 4, 2)
    assert train == (SESSIONS[9], SESSIONS[4], SESSIONS[7])
    assert validation == (SESSIONS[9], SESSIONS[8], SESSIONS[9])  # acaba en el corte, antes de la prueba


def test_division_de_ajuste_incompleta_falla():
    with pytest.raises(ValueError):
        tuning_windows(SESSIONS, periods(), 1, 4, 1)


def test_validacion_interna_es_la_ultima_fraccion():
    fit, validation = validation_split(SESSIONS, (SESSIONS[19], SESSIONS[10], SESSIONS[19]), 0.2)
    assert fit == (SESSIONS[19], SESSIONS[10], SESSIONS[17])
    assert validation == (SESSIONS[19], SESSIONS[18], SESSIONS[19])  # mismo corte: mismo universo


def test_mascara_usa_los_miembros_en_el_corte():
    close = pd.DataFrame(1.0, index=SESSIONS, columns=list(TICKERS))
    mask = observation_mask(close, TICKERS, lp.test_windows(periods())[:1])
    # Corte 2020-01-13: A y C son miembros; C se prueba aunque salga del índice; B entra después y no cuenta.
    assert mask["A"].sum() == 10 and mask["C"].sum() == 10 and mask["B"].sum() == 0
    assert mask.index[mask["A"]].min() == SESSIONS[10]


def test_entrenamiento_y_prueba_no_se_solapan():
    close = pd.DataFrame(1.0, index=SESSIONS, columns=list(TICKERS))
    train = observation_mask(close, TICKERS, train_windows(periods())[:1])
    test = observation_mask(close, TICKERS, lp.test_windows(periods())[:1])
    assert not (train & test).any().any()
    assert train["A"].sum() == 6


def test_purga_quita_las_etiquetas_que_cruzan_el_corte():
    close = pd.DataFrame(1.0, index=SESSIONS, columns=list(TICKERS))
    p = periods()
    cut = p.loc[1, "corte"]
    train = observation_mask(close, TICKERS, train_windows(p)[:1])
    # Etiquetas a 3 sesiones: t1 = t + 3 (NaT en las últimas, sin horizonte completo).
    t1 = pd.DataFrame({s: pd.Series(SESSIONS, index=SESSIONS).shift(-3) for s in close.columns})
    kept = purge(train, t1, cut)
    assert kept["A"].sum() == 3  # de las 6 sesiones de entrenamiento, se quitan las 3 últimas
    # Ningún intervalo [t, t1] de lo que queda llega a la prueba.
    assert (t1[kept] <= cut).sum().sum() == kept.sum().sum()


def test_purga_quita_las_observaciones_sin_etiqueta():
    close = pd.DataFrame(1.0, index=SESSIONS, columns=["A"])
    mask = pd.DataFrame(True, index=SESSIONS, columns=["A"])
    t1 = pd.DataFrame({"A": pd.Series(pd.NaT, index=SESSIONS)})
    assert not purge(mask, t1, SESSIONS[-1]).any().any()
