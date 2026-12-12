"""Constructores de gráficos Plotly. Reciben datos y títulos ya traducidos; no calculan nada."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure


def _ajustar(fig: Figure, titulo: str) -> Figure:
    fig.update_layout(
        title=titulo,
        margin={"t": 60, "l": 10, "r": 10, "b": 10},
        legend_title_text="",
        hovermode="x unified",
    )
    return fig


def area_apilada(
    df: pd.DataFrame, x: str, y: str, color: str, titulo: str, ejes: dict[str, str]
) -> Figure:
    fig = px.area(df, x=x, y=y, color=color, labels=ejes)
    return _ajustar(fig, titulo)


def dona(df: pd.DataFrame, nombres: str, valores: str, titulo: str) -> Figure:
    fig = px.pie(df, names=nombres, values=valores, hole=0.5)
    fig.update_layout(
        title=titulo, margin={"t": 60, "l": 10, "r": 10, "b": 10}, legend_title_text=""
    )
    return fig


def lineas(
    df: pd.DataFrame, x: str, y: str, color: str | None, titulo: str, ejes: dict[str, str]
) -> Figure:
    fig = px.line(df, x=x, y=y, color=color, labels=ejes)
    return _ajustar(fig, titulo)
