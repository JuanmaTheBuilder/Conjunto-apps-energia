"""Caché en disco (Parquet) que envuelve a cualquier XMDataPort.

Una consulta de XM se guarda como un archivo por métrica, entidad y mes. Así, volver a
abrir un mes ya descargado no toca la red.

Política de caducidad:
- Meses cerrados hace más de 5 días: permanentes (XM ya no los modifica en la práctica).
- Mes en curso o reciente: se vuelve a pedir si el archivo tiene más de 1 día.
- Listado de recursos: caduca a los 7 días.
"""

from __future__ import annotations

import logging
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from matriz.domain.entities import DateRange
from matriz.domain.ports import XMDataPort

log = logging.getLogger(__name__)

DIA_S = 86_400
RECURSOS_CADUCIDAD_S = 7 * DIA_S
RECIENTE_DIAS = 5
RECIENTE_CADUCIDAD_S = DIA_S


class CachedXMData:
    """Implementa XMDataPort devolviendo datos de disco cuando están vigentes."""

    def __init__(self, origen: XMDataPort, carpeta: Path) -> None:
        self._origen = origen
        self._carpeta = carpeta

    def hourly(self, metric: str, entity: str, rng: DateRange) -> pd.DataFrame:
        partes: list[pd.DataFrame] = []
        for mes in _meses(rng):
            ruta = self._carpeta / f"{metric}_{entity}_{mes.start:%Y-%m}.parquet"
            partes.append(self._leer_o_bajar(ruta, mes, metric, entity))
        datos = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()
        return datos[
            (datos["timestamp"] >= pd.Timestamp(rng.start))
            & (datos["timestamp"] < pd.Timestamp(rng.end + timedelta(days=1)))
        ].reset_index(drop=True)

    def resources(self) -> pd.DataFrame:
        ruta = self._carpeta / "ListadoRecursos.parquet"
        if self._vigente_por_antiguedad(ruta, RECURSOS_CADUCIDAD_S):
            return pd.read_parquet(ruta)
        datos = self._origen.resources()
        self._guardar(datos, ruta)
        return datos

    def _leer_o_bajar(self, ruta: Path, mes: DateRange, metric: str, entity: str) -> pd.DataFrame:
        if self._vigente_mes(ruta, mes):
            log.info("Caché: %s", ruta.name)
            return pd.read_parquet(ruta)
        # Se descarga el mes completo para que el archivo sirva para cualquier rango futuro.
        datos = self._origen.hourly(metric, entity, mes)
        self._guardar(datos, ruta)
        return datos

    def _vigente_mes(self, ruta: Path, mes: DateRange) -> bool:
        """Un archivo de mes sirve si: se descargó con el mes ya cerrado, o si es muy reciente."""
        if not ruta.exists():
            return False
        descargado = date.fromtimestamp(ruta.stat().st_mtime)
        mes_cerrado = mes.end + timedelta(days=RECIENTE_DIAS)
        if descargado >= mes_cerrado:
            return True  # XM ya tenía el mes completo cuando se descargó
        return self._antiguedad_s(ruta) < RECIENTE_CADUCIDAD_S

    def _vigente_por_antiguedad(self, ruta: Path, caducidad_s: float) -> bool:
        return ruta.exists() and self._antiguedad_s(ruta) < caducidad_s

    def _antiguedad_s(self, ruta: Path) -> float:
        return time.time() - ruta.stat().st_mtime

    def _guardar(self, datos: pd.DataFrame, ruta: Path) -> None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        datos.to_parquet(ruta, index=False)


def _meses(rng: DateRange) -> list[DateRange]:
    """Divide un rango en meses calendario completos (para que cada archivo sea un mes)."""
    meses: list[DateRange] = []
    inicio = rng.start
    while inicio <= rng.end:
        primero_siguiente = (inicio.replace(day=28) + timedelta(days=4)).replace(day=1)
        fin_mes = primero_siguiente - timedelta(days=1)
        meses.append(DateRange(inicio.replace(day=1), fin_mes))
        inicio = primero_siguiente
    return meses
