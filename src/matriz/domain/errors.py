"""Errores del dominio. Viven aquí para que la UI los reconozca sin importar infraestructura."""


class XMUnavailable(RuntimeError):
    """La API de XM no respondió o devolvió un error."""


class AnalystUnavailable(RuntimeError):
    """El modelo de IA no está disponible (Ollama apagado, modelo no instalado o IA desactivada)."""
