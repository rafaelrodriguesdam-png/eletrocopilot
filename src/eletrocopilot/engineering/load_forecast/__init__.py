"""Deterministic load forecast algorithms."""

from eletrocopilot.engineering.load_forecast.environment import (
    EnvironmentLoadForecastResult,
    ProjectLoadForecastResult,
    calcular_previsao_carga_ambiente,
    calcular_previsao_carga_projeto,
)

__all__ = [
    "EnvironmentLoadForecastResult",
    "ProjectLoadForecastResult",
    "calcular_previsao_carga_ambiente",
    "calcular_previsao_carga_projeto",
]
