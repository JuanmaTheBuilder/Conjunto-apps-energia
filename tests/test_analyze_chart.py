from matriz.application.analyze_chart import analyze_chart
from matriz.domain.errors import AnalystUnavailable
from matriz.domain.summary import ChartSummary
from matriz.infrastructure.null_analyst import NullAnalyst

RESUMEN = ChartSummary("Demo", ("Energía total: 7569.4 GWh.", "Renovable: 61.3 %."))


class _Fijo:
    def __init__(self, texto: str) -> None:
        self._texto = texto

    def analyze(self, resumen: ChartSummary) -> str:
        return self._texto


class _Caido:
    def analyze(self, resumen: ChartSummary) -> str:
        raise AnalystUnavailable("Ollama apagado (prueba)")


def test_devuelve_el_texto_sin_avisos_si_las_cifras_estan_respaldadas() -> None:
    resultado = analyze_chart(_Fijo("Se generaron 7569.4 GWh, con 61.3 % renovable."), RESUMEN)
    assert resultado.texto is not None
    assert resultado.motivo is None
    assert resultado.sin_respaldo == ()


def test_marca_las_cifras_que_no_estan_en_el_resumen() -> None:
    resultado = analyze_chart(_Fijo("Hubo 12345 GWh y 61.3 % renovable."), RESUMEN)
    assert resultado.sin_respaldo == ("12345",)


def test_con_ia_caida_devuelve_el_motivo_y_no_el_texto() -> None:
    resultado = analyze_chart(_Caido(), RESUMEN)
    assert resultado.texto is None
    assert resultado.motivo == "Ollama apagado (prueba)"


def test_con_ia_desactivada_no_falla() -> None:
    resultado = analyze_chart(NullAnalyst(), RESUMEN)
    assert resultado.texto is None
    assert resultado.motivo is not None
    assert "desactivada" in resultado.motivo


def test_fecha_del_resumen_no_se_marca() -> None:
    # Las fechas no son cifras: ver domain/grounding.py
    resultado = analyze_chart(_Fijo("El 2026-11-01 la generación fue alta."), RESUMEN)
    assert resultado.sin_respaldo == ()
