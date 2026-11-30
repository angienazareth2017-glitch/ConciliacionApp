"""Proyecta las partes utilizables del JSON histórico, sin editar el original."""
import json
from math import isfinite


class HistorialInvalido(ValueError):
    """El payload no permite una proyección histórica fiable."""


_CAMPOS = (
    "etiqueta", "fecha_cierre", "pares_cerrados", "banco_pendiente", "libros_pendiente",
    "libros_anulados", "movs_banco_raw", "movs_libros_raw",
)


def _objeto(pares):
    resultado = {}
    for clave, valor in pares:
        if clave in resultado:
            raise HistorialInvalido("El objeto JSON repite una clave.")
        resultado[clave] = valor
    return resultado


def _normalizar_no_finitos(valor):
    """Hace visibles valores no finitos heredados sin convertirlos en texto financiero."""
    if isinstance(valor, float) and not isfinite(valor):
        return {"valor_no_finito": str(valor)}
    if isinstance(valor, list):
        return [_normalizar_no_finitos(dato) for dato in valor]
    if isinstance(valor, dict):
        return {clave: _normalizar_no_finitos(dato) for clave, dato in valor.items()}
    return valor


def adaptar_payload_historico(payload: str) -> dict:
    """Extrae el detalle normalizado y el resumen, ignorando contenido no autorizado para BI."""
    try:
        origen = json.loads(payload, object_pairs_hook=_objeto)
    except (TypeError, ValueError, RecursionError) as error:
        raise HistorialInvalido("El cierre no contiene JSON legible.") from error
    if not isinstance(origen, dict):
        raise HistorialInvalido("El JSON histórico debe ser un objeto.")
    try:
        return {clave: _normalizar_no_finitos(origen[clave]) for clave in _CAMPOS if clave in origen}
    except RecursionError as error:
        raise HistorialInvalido("El detalle histórico excede la profundidad JSON admitida.") from error
