"""Lectura del perfil CSV aprobado, sin inferir tipos ni signos."""
import csv
from collections import Counter
from dataclasses import dataclass, replace
from io import StringIO
import re

from .comun import CamposMayor, EntradaInvalida, construir_mayor, fecha, importe, moneda, normalizar, observacion, texto
from ..modelos import CERO, VERSION, Alcance, Carga, FilaBancaria, Incidencia, Lote, huella, identificador, json_canonico, sumar


@dataclass(frozen=True)
class PerfilCSV:
    perfil_id: str
    mapeo: tuple[tuple[str, str], ...]
    id_banco_espacio: str | None = None
    version: str = VERSION


EXTRACTO_V01 = PerfilCSV("extracto_sintetico", (
    ("id_banco", "IdBanco"), ("fecha_operacion", "Fecha"), ("moneda", "Moneda"),
    ("importe", "Importe"), ("descripcion_original", "Descripcion"),
    ("referencia_original", "Referencia"), ("contraparte", "Contraparte"),
    ("comprobante", "Comprobante"), ("reversa_de", "ReversaDe"), ("fecha_valor", "FechaValor"),
), "BANCO-SIM")
MAYOR_V01 = PerfilCSV("mayor_sintetico", (
    ("asiento_id", "Asiento"), ("linea_id", "Linea"), ("fecha", "Fecha"),
    ("moneda", "Moneda"), ("importe", "Importe"), ("rol", "Rol"),
    ("cuenta_contable", "CuentaContable"), ("referencia_banco", "RefBanco"), ("anulado", "Anulado"),
))
_ROLES = {"banco_contable", "contrapartida", "otro"}


def _importe_banco(campos):
    if "importe" in campos:
        return importe(campos["importe"])
    entrada, salida = (importe(campos[c]) if campos.get(c) else CERO for c in ("entrada", "salida"))
    if min(entrada, salida) < 0 or (entrada and salida):
        raise EntradaInvalida("signo_ambiguo", "Las columnas separadas requieren una magnitud por fila.")
    if not campos.get("entrada") and not campos.get("salida"):
        raise EntradaInvalida("importe_invalido", "La fila carece de importe.")
    return sumar((entrada, salida.copy_negate()))


def _leer_banco(lote, obs, campos, perfil):
    desc = texto(campos.get("descripcion_original"), "Descripción")
    if re.match(r"^saldo (?:inicial|final|anterior)\b", normalizar(desc)):
        raise EntradaInvalida("omitida_saldo", "Fila de saldo.")
    monto = _importe_banco(campos)
    if monto == 0:
        raise EntradaInvalida("omitida_cero", "Importe igual a cero.")
    return FilaBancaria(
        obs, fecha(campos.get("fecha_operacion")), moneda(campos.get("moneda")), monto,
        desc, texto(campos.get("referencia_original"), "Referencia"),
        texto(campos.get("id_banco"), "IdBanco"), perfil.id_banco_espacio,
        fecha(campos["fecha_valor"]) if campos.get("fecha_valor") else None,
        texto(campos.get("contraparte"), "Contraparte"),
        texto(campos.get("comprobante"), "Comprobante"),
        texto(campos.get("reversa_de"), "ReversaDe"),
    )


def _leer_mayor(lote, obs, campos, perfil):
    rol = campos["rol"]
    if rol not in _ROLES or not campos["asiento_id"].strip() or not campos["linea_id"].strip():
        raise EntradaInvalida("mayor_invalido", "La línea requiere asiento, línea y rol válido.")
    anulado = normalizar(campos["anulado"])
    if anulado not in {"si", "no"}:
        raise EntradaInvalida("anulacion_invalida", "Anulado requiere sí o no.")
    return construir_mayor(lote, obs, CamposMayor(
        campos["asiento_id"], campos["linea_id"], fecha(campos["fecha"]),
        moneda(campos["moneda"], solo_ves=False), importe(campos["importe"]), rol,
        texto(campos.get("cuenta_contable"), "CuentaContable"),
        texto(campos.get("referencia_banco"), "RefBanco"), anulado == "si",
    ))


def _validar_mapeo(perfil, campos, encabezados, esenciales, permitidos):
    asignados = set(campos)
    if len(campos) != len(perfil.mapeo) or len(set(campos.values())) != len(campos):
        raise EntradaInvalida("mapeo_invalido", "El mapeo repite campos o columnas.")
    if asignados - permitidos or not esenciales <= asignados or not {campos[c] for c in esenciales} <= set(encabezados):
        raise EntradaInvalida("mapeo_invalido", "Faltan columnas esenciales o hay campos desconocidos.")


def _preparar(contenido, alcance, nombre, perfil, tipo, modalidad):
    digest = huella(contenido)
    lote = Lote(identificador("lote", alcance.clave, tipo, digest), alcance, tipo, modalidad,
                digest, perfil.perfil_id, perfil.version,
                huella(json_canonico((dict(perfil.mapeo), perfil.id_banco_espacio))),
                nombre, contenido)
    banco = tipo == "extracto"
    mapeo = dict(perfil.mapeo)
    if banco:
        permitido = {c for c, _ in EXTRACTO_V01.mapeo} | {"entrada", "salida"}
        esquemas = mapeo.keys() & {"importe", "entrada", "salida"}
        if esquemas not in ({"importe"}, {"entrada"}, {"salida"}, {"entrada", "salida"}):
            return Carga(replace(lote, estado="rechazado"), incidencias=(
                Incidencia("mapeo_invalido", "Seleccione un importe firmado o columnas separadas.", (lote.lote_id,)),
            ))
        esencial = {"fecha_operacion", "moneda"} | esquemas
    else:
        permitido = {c for c, _ in MAYOR_V01.mapeo}
        esencial = permitido - {"cuenta_contable", "referencia_banco"}
    observaciones, validas, incidencias = [], [], []
    ids = Counter()
    try:
        lector = csv.reader(StringIO(contenido.decode("utf-8-sig"), newline=""), strict=True)
        encabezados = next(lector, [])
        if not encabezados or len(set(encabezados)) != len(encabezados) or not all(encabezados):
            raise EntradaInvalida("encabezado_invalido", "Se requieren encabezados únicos.")
        _validar_mapeo(perfil, mapeo, encabezados, esencial, permitido)
        faltantes = tuple(c for c, columna in mapeo.items() if columna not in encabezados)
        leer = _leer_banco if banco else _leer_mayor
        anterior = lector.line_num
        for ordinal, fila in enumerate(lector, 1):
            lineas = anterior + 1, lector.line_num
            anterior = lector.line_num
            bien_formada = len(fila) == len(encabezados)
            raw = dict(zip(encabezados, fila)) if bien_formada else {"encabezados": encabezados, "celdas": fila}
            obs = observacion(lote, "banco" if banco else "libros", ordinal, raw,
                              fila_fisica=lineas, faltantes=faltantes)
            observaciones.append(obs)
            campos = {campo: raw[col] for campo, col in mapeo.items() if bien_formada and col in raw}
            nativo = campos.get("id_banco")
            if perfil.id_banco_espacio and nativo and nativo.strip():
                ids[nativo] += 1
            try:
                if not any(v.strip() for v in fila):
                    raise EntradaInvalida("omitida_vacia", "Fila CSV vacía.")
                if not bien_formada:
                    raise EntradaInvalida("fila_invalida", "La fila no coincide con los encabezados.")
                validas.append(leer(lote, obs, campos, perfil))
            except EntradaInvalida as error:
                incidencias.append(Incidencia(error.codigo, str(error), (obs.observacion_id,), campos.get("moneda")))
    except (UnicodeDecodeError, csv.Error, EntradaInvalida) as error:
        codigo = error.codigo if isinstance(error, EntradaInvalida) else "csv_invalido"
        return Carga(replace(lote, estado="rechazado"),
                     incidencias=(Incidencia(codigo, str(error), (lote.lote_id,)),))
    lote = replace(lote, estado="aceptado_con_incidencias") if incidencias else lote
    return Carga(
        lote, tuple(observaciones), tuple(validas) if banco else (), () if banco else tuple(validas),
        tuple(incidencias), frozenset(i for i, n in ids.items() if n > 1),
    )


def preparar_extracto(contenido: bytes, alcance: Alcance, nombre="extracto.csv", *, perfil=EXTRACTO_V01, modalidad="M3") -> Carga:
    if modalidad not in {"M2", "M3"}:
        raise ValueError("Un extracto independiente corresponde a M2 o M3.")
    return _preparar(contenido, alcance, nombre, perfil, "extracto", modalidad)


def preparar_mayor(contenido: bytes, alcance: Alcance, nombre="mayor.csv", *, perfil=MAYOR_V01) -> Carga:
    return _preparar(contenido, alcance, nombre, perfil, "mayor", "M2")
