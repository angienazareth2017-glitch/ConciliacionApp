"""Clasificación local y explicable sobre movimientos resueltos."""
from dataclasses import dataclass
import re

from .adaptadores.comun import normalizar
from .modelos import Clasificacion, Evidencia, Incidencia
from .taxonomia import categoria_elegible, naturaleza
from .vinculos import vincular_reverso


# El orden es parte del perfil V0.1. Dentro del mismo nivel, conserva esta prioridad.
_PATRONES = (
    ("R-COB", "ENT.OPE.COB.CLI", r"\bcobranza\s+(?:de\s+)?factura\s+(?:de\s+)?cliente\b", "Cobranza explícita a un cliente"),
    ("R-PRO", "SAL.OPE.PAG.PRO", r"\bpago\s+(?:de\s+)?factura\s+(?:de\s+)?proveedor\b", "Pago explícito a un proveedor"),
    ("R-NOM", "SAL.OPE.PER.NOM", r"\b(?:pago\s+(?:de\s+)?nomina|nomina\s+(?:quincena|lote|corrida))\b", "Corrida de nómina explícita"),
    ("R-IMP", "SAL.OPE.TRI.FIS", r"\bpago\s+(?:de\s+)?(?:iva|islr|impuesto(?:s)?)\b", "Pago de tributo explícito"),
    ("R-PAR", "SAL.OPE.TRI.PAR", r"\baportes?\s+parafiscal(?:es)?\b", "Aporte parafiscal explícito"),
    ("R-COM", "SAL.OPE.GSB.COM", r"\b(?:comision|tarifa)\s+(?:(?:bancaria|por|de)\s+)*(?:servicio|mantenimiento|transferencia|cuenta)\b", "Tarifa por servicio bancario"),
    ("R-GFI", "SAL.FIN.GFI.INT", r"\bintereses?\s+(?:de\s+)?(?:deuda|prestamo)\b", "Interés de deuda explícito"),
    ("R-GFI", "SAL.FIN.GFI.COM", r"\bcomision\s+(?:(?:de\s+)?financiamiento\s+)?(?:de\s+)?prestamo\s+\w", "Comisión de un préstamo identificado"),
    ("R-REN", "ENT.ESP.REN.INT", r"\babono\s+(?:de\s+)?intereses\b", "Abono bancario de intereses"),
    ("R-INV", "SAL.INV.ACT.CPA", r"\b(?:compra|adquisicion)\s+(?:de\s+)?(?:un\s+)?activo\b", "Adquisición explícita de activo"),
    ("R-INV", "ENT.INV.ACT.VTA", r"\bventa\s+(?:de\s+)?(?:un\s+)?activo\b", "Venta explícita de activo"),
    ("R-DEU", "ENT.FIN.DEU.DES", r"\bdesembolso\s+(?:de\s+)?prestamo\s+\w", "Desembolso de préstamo identificado"),
    ("R-DEU", "SAL.FIN.DEU.CAP", r"\bpago\s+(?:de\s+)?capital\s+(?:de\s+)?prestamo\s+\w", "Pago de capital de préstamo identificado"),
    ("R-REI", "ENT.ESP.AJU.REI", r"\b(?:devolucion|reintegro)\b", "Devolución o reintegro acreditado"),
)


@dataclass(frozen=True)
class _Senal:
    categoria: str
    confianza: str
    evidencia: Evidencia


def _bancaria(movimiento, regla, campo, valor, explicacion, vinculo=None):
    return Evidencia(movimiento.origen_primario, campo, valor, explicacion, regla,
                     movimiento.original.observacion.observacion_id, vinculo)


def _senales_banco(movimiento, movimientos, cuentas_propias, referencias_nomina):
    fila = movimiento.original
    senales, incidencias, evidencias_conflicto = [], [], []
    reverso = None
    desc = normalizar(fila.descripcion_original)
    prefijo = naturaleza(fila.importe)
    if fila.reversa_de or re.match(r"^revers[oa]\b", desc):
        if fila.reversa_de:
            reverso = vincular_reverso(movimiento, movimientos)
        if reverso and reverso.estado == "verificado":
            evidencia = _bancaria(movimiento, "R-REV", "reversa_de", fila.reversa_de,
                                  "Original bancario previo y único, con importe opuesto.", reverso.vinculo_id)
            senales.append(_Senal(f"{prefijo}.ESP.AJU.REV", "alta", evidencia))
        else:
            incidencias.extend(reverso.causas if reverso else (
                Incidencia("reverso_sin_original", "Falta la referencia al original bancario.",
                           (fila.observacion.observacion_id,), fila.moneda),
            ))

    if fila.contraparte and fila.comprobante and fila.comprobante in cuentas_propias.get(fila.contraparte, ()):
        sufijo = "REC" if prefijo == "ENT" else "ENV"
        evidencia = _bancaria(movimiento, "R-TRP", "contraparte/comprobante",
                              f"{fila.contraparte} / {fila.comprobante}",
                              "La cuenta contraparte y su comprobante constan en el perfil sintético del propietario.")
        senales.append(_Senal(f"{prefijo}.INT.TRA.{sufijo}", "alta", evidencia))

    # El texto descriptivo de un reverso no clasifica por segunda vez la operación original.
    if not fila.reversa_de and not re.match(r"^revers[oa]\b", desc):
        for regla, categoria, patron, explicacion in _PATRONES:
            if re.search(patron, desc):
                evidencia = _bancaria(movimiento, regla, "descripcion_original", fila.descripcion_original,
                                      explicacion + ".")
                if categoria_elegible(categoria, fila.importe):
                    senales.append(_Senal(categoria, "media", evidencia))
                else:
                    evidencias_conflicto.append(evidencia)
                    incidencias.append(Incidencia(
                        "signo_incompatible", f"La regla {regla} espera un sentido distinto al importe {fila.importe}.",
                        (fila.observacion.observacion_id,), fila.moneda,
                    ))
        if prefijo == "SAL" and fila.referencia_original and fila.referencia_original in referencias_nomina:
            evidencia = _bancaria(movimiento, "R-NOM", "referencia_original", fila.referencia_original,
                                  "Referencia de nómina aprobada en el perfil sintético.")
            senales.append(_Senal("SAL.OPE.PER.NOM", "media", evidencia))
    return senales, incidencias, evidencias_conflicto, reverso


def _senales_mayor(movimiento, vinculos, mayor, homologaciones):
    senales, incidencias, evidencias = [], [], []
    fila = movimiento.original
    for vinculo in vinculos:
        if vinculo.estado == "contradictorio":
            incidencias.extend(vinculo.causas)
            evidencias.append(_bancaria(movimiento, "R-CTB", "referencia_original",
                                        fila.referencia_original or "", "Referencia del movimiento bancario.", vinculo.vinculo_id))
            for evidencia_id in vinculo.evidencia_ids:
                linea = mayor[evidencia_id]
                evidencias.append(Evidencia("mayor", "control", f"{linea.fecha}, {linea.importe} {linea.moneda}",
                                             "Datos contables del vínculo contradictorio.", "R-CTB",
                                             linea.observaciones_ids[0], vinculo.vinculo_id))
            continue
        if vinculo.estado != "verificado":
            continue
        for mov_id, evidencia_id in vinculo.atribuciones:
            if mov_id != movimiento.movimiento_id:
                continue
            linea = mayor[evidencia_id]
            categoria = homologaciones.get(linea.cuenta_contable)
            if not categoria:
                continue
            evidencia = Evidencia("mayor", "cuenta_contable", linea.cuenta_contable,
                                  f"Contrapartida homologada a {categoria}.", "R-CTB",
                                  linea.observaciones_ids[0], vinculo.vinculo_id)
            if categoria_elegible(categoria, fila.importe):
                senales.append(_Senal(categoria, "alta", evidencia))
            else:
                evidencias.append(evidencia)
                incidencias.append(Incidencia("homologacion_incompatible",
                                              "La homologación contable no concuerda con el sentido bancario.",
                                              (fila.observacion.observacion_id, linea.observaciones_ids[0]), fila.moneda))
    return senales, incidencias, evidencias


def evaluar(movimiento, movimientos, vinculos, mayor, homologaciones, cuentas_propias,
            referencias_nomina, confirmada=None):
    fila = movimiento.original
    datos_banco, incidencias, conflicto_banco, reverso = _senales_banco(
        movimiento, movimientos, cuentas_propias, referencias_nomina,
    )
    datos_mayor, alertas, evidencias_conflicto = _senales_mayor(movimiento, vinculos, mayor, homologaciones)
    incidencias.extend(alertas)
    altas_banco = [s for s in datos_banco if s.confianza == "alta"]
    medias_banco = [s for s in datos_banco if s.confianza == "media"]
    senales = altas_banco + datos_mayor + medias_banco
    categorias = {s.categoria for s in senales}
    evidencias = [s.evidencia for s in senales] + conflicto_banco + evidencias_conflicto
    localizadores = tuple(dict.fromkeys(
        (fila.observacion.observacion_id,) + tuple(e.observacion_id for e in evidencias if e.observacion_id)
    ))
    if len(categorias) > 1:
        incidencias.append(Incidencia("categoria_contradictoria", "Las fuentes sustentan categorías incompatibles.",
                                      localizadores, fila.moneda))
    if confirmada and categorias - {confirmada}:
        incidencias.append(Incidencia("confirmacion_en_revision", "La evidencia difiere de la categoría confirmada.",
                                      localizadores, fila.moneda))
    sin_clasificar = f"{naturaleza(fila.importe)}.SCL.SCL.SCL"
    id_ = movimiento.movimiento_id
    if incidencias:
        return Clasificacion(id_, "requiere_revision", "baja", None, None, confirmada, sin_clasificar,
                             tuple(evidencias), tuple(incidencias)), reverso
    if senales:
        primera = senales[0]
        return Clasificacion(id_, "sugerida", primera.confianza, primera.evidencia.regla_id,
                             primera.categoria, confirmada, primera.categoria, tuple(evidencias)), reverso
    original = fila.descripcion_original or fila.referencia_original
    if original and original.strip():
        campo = "descripcion_original" if fila.descripcion_original else "referencia_original"
        evidencias.append(_bancaria(movimiento, "R-NULA", campo, original,
                                    "La señal disponible es insuficiente para sugerir una categoría."))
    return Clasificacion(id_, "sin_clasificar", "baja" if evidencias else "sin_evidencia", "R-NULA",
                         None, confirmada, sin_clasificar, tuple(evidencias)), reverso
