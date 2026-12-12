"""Errores del dominio. Viven aquí para que la UI los reconozca sin importar infraestructura."""


class XMUnavailable(RuntimeError):
    """La API de XM no respondió o devolvió un error."""
