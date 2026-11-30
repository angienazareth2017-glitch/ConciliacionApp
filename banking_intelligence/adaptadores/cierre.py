"""Adaptador de cierres históricos sintéticos sin ejecutar la conciliación."""
from collections import Counter
from dataclasses import dataclass, replace
from typing import Mapping

from .comun import CamposMayor, EntradaInvalida, construir_mayor, fecha, importe, moneda, observacion, texto
from ..modelos import (
    ESTADOS_CONCILIACION, VERSION, Alcance, Carga, FilaBancaria, Incidencia, Lote, ResumenCierre,
    congelar, datos_json, huella, identificador, json_canonico,
)


@dataclass(frozen=True)
class PerfilCierre:
    """Metadatos auditados del fixture, separados de las marcas del consolidado."""
    ordinales_banco_contable: tuple[int, ...] = ()
    estados_banco: tuple[tuple[int, str], ...] = ()
    version: str = VERSION


_CAMPOS_RESUMEN = ("etiqueta", "fecha_cierre", "pares_cerrados", "banco_pendiente", "libros_pendiente", "libros_anulados")
_CAMPOS_PERDIDOS = ("archivo_original", "hoja", "fila_fisica", "id_banco_nativo", "cuenta_contable_original")
_CAMPOS_SERIE = ("id", "origen", "fecha", "monto", "descripcion", "referencia", "moneda")


def preparar_cierre(payload: Mapping, alcance: Alcance, id_cierre: str, *, perfil=PerfilCierre()) -> Carga:
    """El alcance y el ID del cierre proceden de un sobre confiable del fixture."""
    if not id_cierre.strip():
        raise ValueError("El cierre requiere un ID explícito.")
    snapshot = json_canonico(datos_json(payload))
    detalle = {k: datos_json(payload.get(k, [])) for k in ("movs_banco_raw", "movs_libros_raw")}
    lote = Lote(
        identificador("lote", alcance.clave, "cierre", id_cierre, huella(json_canonico(detalle))),
        alcance, "cierre", "M1", huella(snapshot), "cierre_historico", perfil.version,
        huella(json_canonico((perfil.ordinales_banco_contable, perfil.estados_banco))),
        id_cierre, snapshot, id_cierre,
    )
    estados = dict(perfil.estados_banco)
    if len(estados) != len(perfil.estados_banco) or any(n < 1 or estado not in ESTADOS_CONCILIACION for n, estado in estados.items()):
        raise ValueError("El perfil del cierre contiene estados de conciliación inválidos.")
    observaciones, banco, mayor, incidencias = [], [], [], []
    for lado, filas in zip(("banco", "libros"), detalle.values()):
        if not isinstance(filas, list):
            incidencias.append(Incidencia("detalle_invalido", f"La lista de {lado} no es válida.", (lote.lote_id,)))
            continue
        ids_legados = Counter(f["id"] for f in filas if isinstance(f, dict)
                              and f.get("origen") == lado and isinstance(f.get("id"), str) and f["id"].strip())
        for ordinal, fila in enumerate(filas, 1):
            registro = fila if isinstance(fila, dict) else {"valor": fila}
            faltantes = _CAMPOS_PERDIDOS + tuple(c for c in _CAMPOS_SERIE if c not in registro)
            obs = observacion(lote, lado, ordinal, registro, faltantes=faltantes, legado=True)
            observaciones.append(obs)
            try:
                if not isinstance(fila, dict) or fila.get("origen") != lado:
                    raise EntradaInvalida("origen_invalido", f"Se esperaba una fila de {lado}.")
                if obs.id_legado and ids_legados[obs.id_legado] > 1:
                    raise EntradaInvalida("id_legado_repetido", "El cierre repite el ID interno en el mismo origen.")
                dia = fecha(fila.get("fecha"))
                monto = importe(fila.get("monto"))
                divisa = moneda(fila.get("moneda"), solo_ves=lado == "banco")
                ref = texto(fila.get("referencia"), "Referencia")
                if lado == "banco":
                    if monto == 0:
                        raise EntradaInvalida("omitida_cero", "Importe igual a cero.")
                    banco.append(FilaBancaria(
                        obs, dia, divisa, monto, texto(fila.get("descripcion"), "Descripción"), ref,
                        estado_conciliacion=estados.get(ordinal, "desconocido"),
                    ))
                else:
                    rol = "banco_contable" if ordinal in perfil.ordinales_banco_contable else "otro"
                    mayor.append(construir_mayor(lote, obs, CamposMayor(
                        None, None, dia, divisa, monto, rol, None, ref, False,
                    )))
            except EntradaInvalida as error:
                divisa_original = fila.get("moneda") if isinstance(fila, dict) else None
                divisa_original = divisa_original if isinstance(divisa_original, str) else None
                incidencias.append(Incidencia(error.codigo, str(error), (obs.observacion_id,), divisa_original))
    resumen = ResumenCierre(id_cierre, "detalle_disponible" if banco else "sin_detalle",
                            congelar({k: payload[k] for k in _CAMPOS_RESUMEN if k in payload}))
    if not banco:
        incidencias.append(Incidencia("cierre_sin_detalle", "Cierre sin detalle", (lote.lote_id,)))
    lote = replace(lote, estado="aceptado_con_incidencias") if incidencias else lote
    return Carga(lote, tuple(observaciones), tuple(banco), tuple(mayor), tuple(incidencias), resumen=resumen)
