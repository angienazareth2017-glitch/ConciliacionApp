"""Piloto histórico de lectura, habilitado por el servidor para cierres concretos."""
from collections.abc import Mapping
from dataclasses import dataclass
import json
import os
import re

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from historial_bi import analizar_cierres_propios, listar_cierres_propios
from interfaz import render_banner
from vista_bi import render_resultados


RUTA_HISTORIAL_BI = "Inteligencia bancaria"
_CONFIGURACION = "TESORIQ_BI_HISTORIAL"


@dataclass(frozen=True)
class CuentaPiloto:
    alias: str
    cierres: frozenset[str]


def cuenta_piloto(sesion: Mapping) -> CuentaPiloto | None:
    usuario = sesion.get("usuario_id")
    if sesion.get("autenticado") is not True or type(usuario) is not int or not 0 < usuario < 2**63:
        return None
    try:
        valor = os.environ.get(_CONFIGURACION)
        if valor is None:
            valor = st.secrets.get(_CONFIGURACION)
        configuracion = json.loads(valor)
    except (StreamlitSecretNotFoundError, TypeError, ValueError, RecursionError):
        return None
    perfil = configuracion.get(str(usuario)) if isinstance(configuracion, dict) else None
    if not isinstance(perfil, dict):
        return None
    alias, cierres = perfil.get("cuenta"), perfil.get("cierres")
    if not isinstance(alias, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", alias):
        return None
    if not isinstance(cierres, list) or not cierres or any(
        not isinstance(id_, str) or not id_.strip() or "\x00" in id_ for id_ in cierres
    ):
        return None
    return CuentaPiloto(alias, frozenset(cierres))


def _listar(conn, sesion: Mapping):
    conn.read_only = True
    return listar_cierres_propios(conn, sesion_servidor=sesion)


def _analizar(conn, sesion: Mapping, id_cierre: str, cuenta: CuentaPiloto):
    conn.read_only = True
    return analizar_cierres_propios(
        conn,
        sesion_servidor=sesion,
        ids_cierre=(id_cierre,),
        cuenta_id=cuenta.alias,
        cuentas_por_cierre=dict.fromkeys(cuenta.cierres, cuenta.alias),
    )


def render_historial_bi(operar_bd, sesion: Mapping, cuenta: CuentaPiloto) -> None:
    render_banner(RUTA_HISTORIAL_BI, "Piloto de solo lectura de conciliaciones históricas.")
    st.caption(f"Cuenta del piloto · {cuenta.alias} · VES")
    cierres = {
        fila["id_cierre"]: f'{str(fila["creado_en"]).split(".", 1)[0]} UTC · {fila["id_cierre"]}'
        for fila in operar_bd(_listar, sesion)
        if fila["id_cierre"] in cuenta.cierres
    }
    if not cierres:
        st.info("No hay cierres disponibles para la cuenta del piloto.")
        return

    elegido = st.selectbox(
        "Cierre para analizar", tuple(cierres), index=None, format_func=cierres.__getitem__,
        placeholder="Selecciona un cierre", key="bi_cierre_historico",
    )
    if elegido not in cierres:
        return

    resultado = operar_bd(_analizar, sesion, elegido, cuenta)
    for incidencia in resultado.incidencias:
        st.warning(incidencia.motivo)
    if resultado.informe is not None:
        st.caption("Los totales incluyen los movimientos bancarios válidos en VES del cierre elegido.")
        render_resultados(resultado.informe)
