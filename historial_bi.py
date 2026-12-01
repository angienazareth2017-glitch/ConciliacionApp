"""Acceso de solo lectura a cierres propios para Banking Intelligence.

La futura vista deberá entregar un contexto de sesión obtenido en el servidor.
El identificador del cierre es el único valor de selección de la consulta.
"""
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

from banking_intelligence import Alcance, Informe, Piloto
from banking_intelligence.adaptadores.historial import HistorialInvalido, adaptar_payload_historico
from banking_intelligence.modelos import Incidencia


_LISTAR_PROPIOS = """
    SELECT h.id_cierre, h.creado_en
    FROM tesoriq.historial AS h
    JOIN tesoriq.usuarios AS u ON u.id = h.usuario_id AND u.activo
    WHERE h.usuario_id = %s
    ORDER BY h.creado_en DESC, h.id DESC
"""
_LEER_PROPIO = """
    SELECT h.usuario_id, h.id_cierre, h.payload
    FROM tesoriq.historial AS h
    JOIN tesoriq.usuarios AS u ON u.id = h.usuario_id AND u.activo
    WHERE h.usuario_id = %s AND h.id_cierre = %s
"""


@dataclass(frozen=True)
class CierrePropio:
    usuario_id: int
    id_cierre: str
    payload: str = field(repr=False)


@dataclass(frozen=True)
class ResultadoHistorial:
    informe: Informe | None
    incidencias: tuple[Incidencia, ...]


def _usuario_autenticado(sesion_servidor: Mapping) -> int | None:
    id_ = sesion_servidor.get("usuario_id")
    if sesion_servidor.get("autenticado") is True and type(id_) is int and 0 < id_ < 2**63:
        return id_
    return None


def _id_valido(id_cierre: object) -> bool:
    return isinstance(id_cierre, str) and bool(id_cierre.strip()) and "\x00" not in id_cierre


def listar_cierres_propios(conn, *, sesion_servidor: Mapping) -> tuple[dict, ...]:
    """Lista solo identificadores y fechas del propietario activo."""
    usuario = _usuario_autenticado(sesion_servidor)
    if usuario is None:
        return ()
    filas = conn.execute(_LISTAR_PROPIOS, (usuario,)).fetchall()
    return tuple({"id_cierre": fila["id_cierre"], "creado_en": fila["creado_en"]} for fila in filas)


def leer_cierre_propio(conn, *, sesion_servidor: Mapping, id_cierre: str) -> CierrePropio | None:
    """Devuelve el mismo resultado vacío ante ausencia, revocación o propiedad ajena."""
    usuario = _usuario_autenticado(sesion_servidor)
    if usuario is None or not _id_valido(id_cierre):
        return None
    fila = conn.execute(_LEER_PROPIO, (usuario, id_cierre)).fetchone()
    if fila is None or fila["usuario_id"] != usuario or fila["id_cierre"] != id_cierre:
        return None
    return CierrePropio(usuario, id_cierre, fila["payload"])


def analizar_cierres_propios(
    conn, *, sesion_servidor: Mapping, ids_cierre: Iterable[str],
    cuenta_id: str, cuentas_por_cierre: Mapping[str, str],
) -> ResultadoHistorial:
    """Usa una cuenta cuya asignación de cierres proviene del servidor.

    El esquema histórico no permite inferir las asignaciones a partir del payload.
    Los cierres autorizados que carecen de asignación quedan excluidos del análisis.
    """
    usuario = _usuario_autenticado(sesion_servidor)
    if usuario is None:
        return ResultadoHistorial(None, (Incidencia("sesion_requerida", "Se requiere una sesión autenticada."),))
    alcance = Alcance(propietario_id=str(usuario), cuenta_id=cuenta_id)
    incidencias = []
    piloto = Piloto(alcance)
    consultados = set()
    aceptados = False

    for id_cierre in ids_cierre:
        if _id_valido(id_cierre):
            if id_cierre in consultados:
                continue
            consultados.add(id_cierre)
        cierre = leer_cierre_propio(conn, sesion_servidor=sesion_servidor, id_cierre=id_cierre)
        if cierre is None:
            incidencias.append(Incidencia("cierre_no_disponible", "El cierre solicitado no está disponible."))
            continue
        if cuentas_por_cierre.get(cierre.id_cierre) != alcance.cuenta_id:
            incidencias.append(Incidencia("cuenta_no_atribuida", "El cierre carece de asignación a la cuenta seleccionada.",
                                          (cierre.id_cierre,)))
            continue
        try:
            payload = adaptar_payload_historico(cierre.payload)
        except HistorialInvalido:
            incidencias.append(Incidencia("payload_invalido", "El cierre no tiene un objeto JSON legible.",
                                          (cierre.id_cierre,)))
            continue
        piloto.cargar_cierre(payload, alcance=alcance, id_cierre=cierre.id_cierre)
        aceptados = True

    return ResultadoHistorial(piloto.informe() if aceptados else None, tuple(incidencias))
