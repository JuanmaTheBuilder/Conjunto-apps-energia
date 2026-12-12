"""Puerto falso de XM para las pruebas: no usa red y cuenta las llamadas."""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from matriz.domain.entities import DateRange


@dataclass
class FakeXM:
    """Devuelve series generadas en memoria: un valor constante por hora y por código."""

    series: dict[tuple[str, str], list[tuple[str, float]]] = field(default_factory=dict)
    recursos: pd.DataFrame = field(
        default_factory=lambda: pd.DataFrame(columns=["Code", "EnerSource"])
    )
    llamadas: list[tuple[str, str, DateRange]] = field(default_factory=list)

    def hourly(self, metric: str, entity: str, rng: DateRange) -> pd.DataFrame:
        self.llamadas.append((metric, entity, rng))
        filas: list[dict[str, object]] = []
        for codigo, valor in self.series.get((metric, entity), []):
            for dia in pd.date_range(rng.start, rng.end, freq="D"):
                for hora in range(24):
                    filas.append(
                        {
                            "timestamp": dia + pd.Timedelta(hours=hora),
                            "code": codigo,
                            "value": valor,
                        }
                    )
        return pd.DataFrame(filas, columns=["timestamp", "code", "value"])

    def resources(self) -> pd.DataFrame:
        return self.recursos.copy()
