"""Validaciones y procedencia compartidas de las entradas del piloto."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import re
import unicodedata

from ..modelos import LineaMayor, Observacion, congelar, identificador


class EntradaInvalida(ValueError):
    def __init__(self, codigo: str, mensaje: str):
        super().__init__(mensaje)
        self.codigo = codigo


def normalizar(valor: str | None) -> str:
    descompuesto = unicodedata.normalize("NFD", valor or "").casefold()
    texto = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return " ".join(texto.split())


def texto(valor, campo: str) -> str | None:
    if valor is None or valor == "":
        return None
    if not isinstance(valor, str):
        raise EntradaInvalida("texto_invalido", f"{campo} requiere texto.")
    return valor


def fecha(valor) -> date:
    if not isinstance(valor, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valor):
        raise EntradaInvalida("fecha_invalida", "Se requiere una fecha ISO AAAA-MM-DD.")
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise EntradaInvalida("fecha_invalida", "La fecha indicada no existe.") from None


def importe(valor) -> Decimal:
    if not isinstance(valor, str) or not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", valor.strip()):
        raise EntradaInvalida("importe_invalido", "Se requiere un decimal con punto, sin miles.")
    entero, _, fraccion = valor.strip().partition(".")
    if fraccion[2:].strip("0"):
        raise EntradaInvalida("precision_invalida", "El importe no es representable con dos decimales.")
    return Decimal(f"{entero}.{fraccion[:2].ljust(2, '0')}")


def moneda(valor, *, solo_ves: bool = True) -> str:
    if not isinstance(valor, str) or not re.fullmatch(r"[A-Z]{3}", valor):
        raise EntradaInvalida("moneda_invalida", "Se requiere un código de moneda explícito.")
    if solo_ves and valor != "VES":
        raise EntradaInvalida("moneda_incompatible", "El extracto del piloto debe estar en VES.")
    return valor


def observacion(lote, lado, ordinal, registro, *, fila_fisica=None, faltantes=(), legado=False):
    id_legado = registro.get("id") if legado else None
    return Observacion(
        identificador("observacion", lote.lote_id, lado, ordinal), lote.lote_id, lado, ordinal,
        congelar(registro), "historica_normalizada" if legado else "fila_original",
        tuple(faltantes), fila_fisica, id_legado=id_legado if isinstance(id_legado, str) else None,
    )


@dataclass(frozen=True)
class CamposMayor:
    asiento_id: str | None
    linea_id: str | None
    fecha: date
    moneda: str
    importe: Decimal
    rol: str
    cuenta_contable: str | None
    referencia_banco: str | None
    anulado: bool


def construir_mayor(lote, obs, campos: CamposMayor) -> LineaMayor:
    c = campos
    posicion = (c.asiento_id, c.linea_id) if c.asiento_id and c.linea_id else (obs.observacion_id,)
    id_ = identificador("evidencia_contable", lote.alcance.clave, posicion,
                        c.fecha.isoformat(), c.moneda, format(c.importe, ".2f"), c.rol,
                        c.cuenta_contable, c.referencia_banco, c.anulado)
    comparable = c.importe if c.rol == "banco_contable" and c.moneda == "VES" else None
    return LineaMayor(id_, lote.alcance, (obs.observacion_id,), c.asiento_id, c.linea_id,
                      c.fecha, c.moneda, c.importe, c.rol, c.cuenta_contable,
                      c.referencia_banco, c.anulado, comparable)
