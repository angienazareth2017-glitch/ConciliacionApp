"""Vínculos contables y bancarios de lectura independientes de C1–C4."""
from collections import Counter, defaultdict
from dataclasses import replace

from .modelos import Incidencia, Vinculo, identificador, sumar


def _ids(movimientos, evidencias, regla):
    movs = tuple(sorted({m.movimiento_id for m in movimientos}))
    evs = tuple(sorted({e.evidencia_contable_id for e in evidencias}))
    return identificador("vinculo", regla, movs, evs), movs, evs


def _vinculo(movimientos, evidencias, regla, estado, causas=(), atribuciones=()):
    return Vinculo(*_ids(movimientos, evidencias, regla), regla, estado,
                   tuple(causas), tuple(sorted(set(atribuciones))))


def _localizadores(movimiento, evidencias):
    return (movimiento.original.observacion.observacion_id,) + tuple(
        id_ for evidencia in evidencias for id_ in evidencia.observaciones_ids
    )


def _mismo_nucleo(banco, contable):
    return (banco.moneda, banco.fecha_operacion, banco.importe) == (contable.moneda, contable.fecha, contable.importe)


def _mayor_explicito(grupo, movimientos, mayor, asientos_anulados):
    ids_banco, ids_mayor = set(grupo.movimiento_ids), set(grupo.evidencia_ids)
    asignaciones = set(grupo.atribuciones)
    if not ids_banco or not ids_mayor or not ids_banco <= movimientos.keys() or not ids_mayor <= mayor.keys():
        return None, Incidencia("grupo_invalido", "El grupo requiere miembros disponibles en la sesión.")
    movs = [movimientos[id_] for id_ in sorted(ids_banco)]
    evidencias = [mayor[id_] for id_ in sorted(ids_mayor)]
    anclas = [e for e in evidencias if e.rol == "banco_contable"]
    asientos_ancla = {e.asiento_id for e in anclas if e.asiento_id}
    if any(m not in ids_banco or e not in ids_mayor or mayor[e].rol != "contrapartida"
           or mayor[e].asiento_id not in asientos_ancla for m, e in asignaciones):
        return None, Incidencia("grupo_invalido", "La atribución requiere una contrapartida del grupo.")
    comparables = [e.importe_comparable_ves for e in anclas]
    total_banco = sumar(m.original.importe for m in movs)
    if (not anclas or any(e.anulado or e.asiento_id in asientos_anulados or e.moneda != "VES" for e in evidencias)
            or any(i is None for i in comparables) or sumar(comparables) != total_banco):
        causa = Incidencia("grupo_contradictorio",
                           "Verifique los roles, las monedas, los asientos anulados y los importes comparables del grupo.",
                           tuple(o for m in movs for o in _localizadores(m, evidencias)))
        return _vinculo(movs, evidencias, "V-GRUPO", "contradictorio", (causa,)), None
    return _vinculo(movs, evidencias, "V-GRUPO", "verificado", atribuciones=asignaciones), None


def vincular_mayor(movimientos, mayor, grupos=()):
    vinculos, incidencias = {}, []
    resueltos_por_grupo = set()
    asientos_anulados = {e.asiento_id for e in mayor.values() if e.anulado and e.asiento_id}
    declarados = defaultdict(list)
    for grupo in grupos:
        vinculo, incidencia = _mayor_explicito(grupo, movimientos, mayor, asientos_anulados)
        if incidencia:
            incidencias.append(incidencia)
        else:
            declarados[vinculo.vinculo_id].append(vinculo)
    conteos = Counter(id_ for versiones in declarados.values()
                      for id_ in (versiones[0].movimiento_ids + versiones[0].evidencia_ids))
    for versiones in declarados.values():
        vinculo = versiones[0]
        ids = vinculo.movimiento_ids + vinculo.evidencia_ids
        if any(conteos[id_] > 1 for id_ in ids) or any(v != vinculo for v in versiones):
            causa = Incidencia("grupo_superpuesto", "Los grupos comparten miembros o declaran atribuciones distintas.", ids)
            vinculo = replace(vinculo, estado="contradictorio", causas=vinculo.causas + (causa,), atribuciones=())
        vinculos[vinculo.vinculo_id] = vinculo
        if vinculo.estado == "verificado":
            resueltos_por_grupo.update(vinculo.movimiento_ids)

    contable_por_ref, por_asiento, banco_por_ref = defaultdict(list), defaultdict(list), defaultdict(list)
    for e in mayor.values():
        if e.anulado or e.asiento_id in asientos_anulados:
            continue
        if e.referencia_banco:
            contable_por_ref[e.referencia_banco].append(e)
        if e.asiento_id:
            por_asiento[e.asiento_id].append(e)
    for m in movimientos.values():
        if m.original.referencia_original:
            banco_por_ref[m.original.referencia_original].append(m)

    for ref, bancos in banco_por_ref.items():
        lineas = contable_por_ref[ref]
        if not lineas:
            continue
        anclas = tuple(e for e in lineas if e.rol == "banco_contable")
        for movimiento in bancos:
            if movimiento.movimiento_id in resueltos_por_grupo:
                continue
            vinculo = _vincular_referencia(movimiento, bancos, anclas, lineas, por_asiento)
            vinculos[vinculo.vinculo_id] = vinculo

    verificados = {id_ for v in vinculos.values() if v.estado == "verificado" for id_ in v.evidencia_ids}
    for asiento, lineas in por_asiento.items():
        if all(e.evidencia_contable_id not in verificados for e in lineas):
            incidencias.append(Incidencia("asiento_sin_vinculo_verificado",
                                          f"El asiento {asiento} carece de un vínculo bancario verificable.",
                                          tuple(o for e in lineas for o in e.observaciones_ids)))
    return tuple(vinculos.values()), tuple(incidencias)


def _vincular_referencia(movimiento, bancos, anclas, lineas, por_asiento):
    fila = movimiento.original
    exactas = [e for e in anclas if _mismo_nucleo(fila, e)]
    misma_partida = [m for m in bancos if m.original.control == fila.control]
    if len(exactas) == 1 and len(misma_partida) == 1:
        ancla = exactas[0]
        asiento = por_asiento.get(ancla.asiento_id, ())
        if sum(e.rol == "banco_contable" for e in asiento) > 1:
            causa = Incidencia("grupo_requiere_atribucion", "El asiento contiene varias líneas bancarias y requiere un grupo explícito.",
                               _localizadores(movimiento, asiento))
            return _vinculo((movimiento,), asiento, "V-REF", "candidato", (causa,))
        contra = tuple(e for e in asiento
                       if e.rol == "contrapartida" and e.referencia_banco in {None, fila.referencia_original})
        evidencias = (ancla,) + contra
        if any(e.moneda != fila.moneda for e in contra):
            causa = Incidencia("mayor_contradictorio", "La contrapartida del asiento tiene una moneda distinta.",
                               _localizadores(movimiento, evidencias))
            return _vinculo((movimiento,), evidencias, "V-REF", "contradictorio", (causa,))
        return _vinculo((movimiento,), evidencias, "V-REF", "verificado",
                        atribuciones=((movimiento.movimiento_id, e.evidencia_contable_id) for e in contra))
    if not exactas and len(bancos) == len(anclas) == 1:
        e = anclas[0]
        comparacion = (f"Referencia {fila.referencia_original}: "
                       f"banco {fila.fecha_operacion}, {fila.importe} {fila.moneda} y "
                       f"mayor {e.fecha}, {e.importe} {e.moneda}.")
        causa = Incidencia("mayor_contradictorio", comparacion, _localizadores(movimiento, (e,)))
        return _vinculo((movimiento,), (e,), "V-REF", "contradictorio", (causa,))
    candidatas = exactas or anclas or lineas
    causa = Incidencia("mayor_ambiguo", "La referencia no determina una relación contable única y válida.",
                       _localizadores(movimiento, candidatas))
    return _vinculo((movimiento,), candidatas, "V-REF", "candidato", (causa,))


def vincular_reverso(movimiento, movimientos):
    fila = movimiento.original
    ref = fila.reversa_de
    por_id = tuple(m for m in movimientos.values() if any(id_ == ref for _, id_ in m.identificadores_banco))
    originales = por_id or tuple(m for m in movimientos.values() if m.original.referencia_original == ref)
    candidatos = tuple(m for m in originales if m.movimiento_id != movimiento.movimiento_id)
    valido = len(candidatos) == 1 and (
        candidatos[0].original.moneda == fila.moneda
        and candidatos[0].original.fecha_operacion < fila.fecha_operacion
        and candidatos[0].original.importe == fila.importe.copy_negate()
    )
    if valido:
        return _vinculo((movimiento, candidatos[0]), (), "V-REV", "verificado")
    ids = (fila.observacion.observacion_id,) + tuple(m.original.observacion.observacion_id for m in candidatos)
    causa = Incidencia("reverso_sin_original", "El reverso requiere un original previo, único y de importe opuesto.", ids)
    return _vinculo((movimiento, *candidatos), (), "V-REV", "candidato", (causa,))
