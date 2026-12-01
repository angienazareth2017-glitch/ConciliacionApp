"""Presentación de resultados de Banking Intelligence en Streamlit."""
from decimal import Decimal
from html import escape
from pathlib import Path

import streamlit as st

from banking_intelligence import Informe
from banking_intelligence.taxonomia import CATALOGO


_ESTILOS = Path(__file__).with_name("assets") / "bi_resultados.css"
_ESTADOS = {
    "sugerida": "Con sugerencia",
    "sin_clasificar": "Sin clasificar",
    "requiere_revision": "En revisión",
}
_CONCILIACION = {
    "sin_evaluar": "Sin evaluar", "pendiente": "Pendiente", "conciliado": "Conciliado",
    "revertido": "Revertido", "desconocido": "Desconocido",
}
_CONFIANZA = {"alta": "Alta", "media": "Media", "baja": "Baja", "sin_evidencia": "Sin evidencia"}
_FUENTES = {"extracto": "Extracto bancario", "mayor": "Mayor analítico", "cierre": "Cierre histórico"}
_ICONOS = {"movimientos": "receipt_long", "entradas": "south_west", "salidas": "north_east", "total": "account_balance_wallet"}


def _monto(valor: Decimal | str) -> str:
    return f"{Decimal(valor):,.2f}".translate(str.maketrans(",.-", ".,−"))


def _icono(nombre: str) -> str:
    return f'<span class="bi-icono" aria-hidden="true">{_ICONOS[nombre]}</span>'


def _nombre_movimiento(mov: dict) -> str:
    ids = mov["identificadores_banco"]
    return mov["id_banco"] or (ids[0][1] if ids else None) or mov["id_legado"] or mov["movimiento_id"]


def _categoria(codigo: str | None) -> str:
    return CATALOGO[codigo].subcategoria if codigo else "—"


def _movimientos(informe: Informe, informe_json: dict) -> list[dict]:
    return [
        {**salida, "id_legado": mov.original.observacion.id_legado}
        for mov, salida in zip(informe.movimientos, informe_json["movimientos"])
    ]


def _filtrar(filas: list[dict], estados: list[str], signo: str, consulta: str) -> list[dict]:
    consulta = consulta.strip().casefold()
    resultado = []
    for fila in filas:
        clasificacion = fila["clasificacion"]
        if estados and clasificacion["resultado_evaluacion"] not in estados:
            continue
        entrada = Decimal(fila["importe"]) > 0
        if (signo == "Entradas" and not entrada) or (signo == "Salidas" and entrada):
            continue
        buscable = " ".join(filter(None, (
            _nombre_movimiento(fila), fila["referencia_original"], fila["descripcion_original"],
            _categoria(clasificacion["categoria_sugerida_id"]),
        )))
        if consulta in buscable.casefold():
            resultado.append(fila)
    return resultado


def _tarjetas(controles: dict, conjunto: str) -> None:
    datos = (
        ("Movimientos", str(controles["movimientos_resueltos"]), "movimientos", ""),
        ("Entradas", _monto(controles["entradas"]), "entradas", "VES"),
        ("Salidas", _monto(controles["salidas"]), "salidas", "VES"),
        ("Total firmado", _monto(controles["total_firmado"]), "total", "VES"),
    )
    tarjetas = "".join(
        f'<div class="bi-metrica"><dt>{_icono(icono)}{titulo}</dt>'
        f'<dd>{valor} <small>{unidad}</small></dd></div>'
        for titulo, valor, icono, unidad in datos
    )
    st.html(f'<dl class="bi-metricas" aria-label="Controles · {conjunto}">{tarjetas}</dl>')


def _evaluacion(controles: dict) -> None:
    st.subheader("Clasificación", anchor=False)
    st.caption("Conteo e importe por resultado de evaluación.")
    filas = []
    for estado in controles["por_estado"]:
        proporcion = 100 * estado.cantidad / max(1, controles["movimientos_resueltos"])
        filas.append(
            f'<li class="bi-resultado bi-{estado.estado}">'
            f'<strong>{_ESTADOS[estado.estado]}</strong><small>{estado.cantidad} · {_monto(estado.importe)} VES</small>'
            f'<span class="bi-pista" aria-hidden="true"><span style="width:{proporcion:.2f}%"></span></span></li>'
        )
    st.html(f'<ul class="bi-distribucion">{"".join(filas)}</ul>')


def _identidad(controles: dict, informe: Informe, movimientos: dict[str, dict], ayuda_solapamiento: bool) -> None:
    st.subheader("Identidad en revisión", anchor=False)
    cantidad = controles["observaciones_en_revision"]
    etiqueta = "observación" if cantidad == 1 else "observaciones"
    st.html(
        f'<div class="bi-revision-importe"><strong>{_monto(controles["importe_en_revision"])} VES</strong>'
        f'<br><span>{cantidad} {etiqueta} fuera del total firmado</span></div>'
    )
    if cantidad:
        with st.expander("Ver observaciones y candidatos"):
            for revision in informe.revisiones_identidad:
                fila = revision.fila
                nombres = ", ".join(_nombre_movimiento(movimientos[id_]) for id_ in revision.candidatos) or "Sin candidato"
                st.text(f"{fila.id_banco or fila.observacion.id_legado} · {_monto(fila.importe)} {fila.moneda}")
                st.caption(f"{revision.motivo.motivo} Candidatos: {nombres}.")
    elif ayuda_solapamiento:
        st.caption("Activa el ejemplo de solapamiento en la barra lateral para ver T08.")
    else:
        st.caption("No hay observaciones con identidad ambigua.")


def _tabla(filas: list[dict], *, laboratorio: bool) -> None:
    registros = []
    for fila in filas:
        c = fila["clasificacion"]
        registros.append({
            "Movimiento": _nombre_movimiento(fila),
            "Fecha": fila["fecha_operacion"],
            "Descripción": fila["descripcion_original"] or "—",
            "Referencia": fila["referencia_original"] or "—",
            "Importe VES": float(Decimal(fila["importe"])) if laboratorio else _monto(fila["importe"]),
            "Evaluación": _ESTADOS[c["resultado_evaluacion"]],
            "Categoría sugerida": _categoria(c["categoria_sugerida_id"]),
            "Confirmación": _categoria(c["categoria_confirmada_id"]) if c["categoria_confirmada_id"] else "Sin confirmar",
            "Conciliación": _CONCILIACION[fila["estado_conciliacion"]],
        })
    importe_columna = (
        st.column_config.NumberColumn(format="%.2f", alignment="right", width=110)
        if laboratorio else st.column_config.TextColumn(alignment="right", width="medium")
    )
    st.dataframe(registros, hide_index=True, width="stretch", height=min(354, 38 * len(registros) + 47),
                 column_config={
                     "Movimiento": st.column_config.TextColumn(width=90),
                     "Fecha": st.column_config.TextColumn(width=96),
                     "Descripción": st.column_config.TextColumn(width=152),
                     "Referencia": st.column_config.TextColumn(width=88),
                     "Importe VES": importe_columna,
                     "Evaluación": st.column_config.TextColumn(width=110),
                     "Categoría sugerida": st.column_config.TextColumn(width=130),
                     "Confirmación": st.column_config.TextColumn(width=105),
                     "Conciliación": st.column_config.TextColumn(width=98),
                 })


def _evidencia(seleccion: dict, datos: dict) -> None:
    c = seleccion["clasificacion"]
    estado = c["resultado_evaluacion"]
    confirmacion = _categoria(c["categoria_confirmada_id"]) if c["categoria_confirmada_id"] else "Sin confirmar"
    conciliacion = _CONCILIACION[seleccion["estado_conciliacion"]]
    st.html(
        '<div class="bi-ejes">'
        f'<span class="bi-estado bi-{estado}">Evaluación · {_ESTADOS[estado]}</span>'
        f'<span class="bi-estado">Confirmación · {escape(confirmacion)}</span>'
        f'<span class="bi-estado">Conciliación · {conciliacion}</span></div>'
    )
    if c["categoria_sugerida_id"]:
        st.caption("Categoría sugerida · " + " › ".join(CATALOGO[c["categoria_sugerida_id"]].ruta))
    if c["categoria_confirmada_id"]:
        st.caption(f"Categoría confirmada · {confirmacion}")
    regla = c["regla_id"] or "Sin regla ganadora"
    st.caption(f"Regla · {regla} v{c['regla_version']}  |  Confianza · {_CONFIANZA[c['confianza']]}")
    for incidencia in c["incidencias"]:
        st.warning(incidencia["motivo"])
    observaciones = {o["observacion_id"]: o for o in datos["observaciones"]}
    lotes = {l["lote_id"]: l for l in datos["lotes"]}
    tarjetas = []
    for e in c["evidencias"]:
        obs = observaciones.get(e["observacion_id"])
        fuente = _FUENTES.get(e["fuente"], e["fuente"])
        localizador = ""
        if obs:
            lote = lotes[obs["lote_id"]]
            rango = obs["fila_fisica"]
            posicion = f"Línea {rango[0]}" if rango else f"Registro histórico {obs['ordinal']}"
            if rango and rango[0] != rango[1]:
                posicion = f"Líneas {rango[0]}–{rango[1]}"
            localizador = f"{lote['nombre_visible']} · {posicion}"
        tarjetas.append(
            '<article class="bi-evidencia">'
            f'<strong>{escape(fuente)} · {escape(e["regla_id"])}</strong>'
            f'<p>{escape(e["senal"])}</p><p>{escape(e["explicacion"])}</p>'
            f'<span class="bi-meta">{escape(localizador)}</span></article>'
        )
    if tarjetas:
        st.html(f'<div class="bi-evidencias">{"".join(tarjetas)}</div>')
    else:
        st.caption("Este movimiento no tiene evidencia suficiente para una sugerencia.")
    with st.expander("Ver originales y vínculos"):
        for obs_id in seleccion["observaciones_ids"]:
            obs = observaciones[obs_id]
            if obs["calidad"] == "historica_normalizada":
                st.caption("Detalle histórico normalizado · " + ", ".join(obs["campos_faltantes"]))
            st.json(obs["registro_original"], expanded=False)
        vinculos = [v for v in datos["vinculos"] if v["vinculo_id"] in seleccion["vinculos_ids"]]
        if vinculos:
            ids = {id_ for vinculo in vinculos for id_ in vinculo["evidencia_ids"]}
            st.json({"vinculos": vinculos, "mayor": [
                linea for linea in datos["evidencias_contables"] if linea["evidencia_contable_id"] in ids
            ]}, expanded=False)


def render_resultados(informe: Informe, *, laboratorio: bool = False, ayuda_solapamiento: bool = False) -> None:
    st.html(_ESTILOS)
    datos = informe.como_dict()
    movimientos = _movimientos(informe, datos)
    controles = informe.controles()
    conjunto = "la muestra" if laboratorio else "el cierre seleccionado"
    _tarjetas(controles, conjunto)
    with st.container(key="bi_paneles"):
        col_eval, col_identidad = st.columns((1.55, 1), gap="medium")
        with col_eval, st.container(key="bi_evaluacion"):
            _evaluacion(controles)
        with col_identidad, st.container(key="bi_identidad"):
            _identidad(controles, informe, {f["movimiento_id"]: f for f in movimientos}, ayuda_solapamiento)

    st.header("Movimientos bancarios", anchor=False)
    with st.container(key="bi_filtros"):
        a, b, c = st.columns((1.25, .8, 1.2))
        estados = a.multiselect("Estado de evaluación", tuple(_ESTADOS),
                                format_func=_ESTADOS.__getitem__, placeholder="Todos los estados")
        sentido = b.selectbox("Sentido", ("Todos", "Entradas", "Salidas"))
        consulta = c.text_input("Buscar movimiento", placeholder="Descripción, referencia o categoría")
    filas = _filtrar(movimientos, estados, sentido, consulta)
    st.caption(f"Mostrando {len(filas)} de {len(movimientos)} movimientos. Los indicadores corresponden a {conjunto}.")
    if filas:
        if not laboratorio:
            orden = st.selectbox("Orden de importes", ("Orden del cierre", "Menor a mayor", "Mayor a menor"))
            if orden != "Orden del cierre":
                filas.sort(key=lambda fila: Decimal(fila["importe"]), reverse=orden == "Mayor a menor")
        _tabla(filas, laboratorio=laboratorio)
        st.header("Evidencia del movimiento", anchor=False)
        por_id = {f["movimiento_id"]: f for f in filas}
        ids = tuple(por_id)
        preferida = next((f["movimiento_id"] for f in filas if f["clasificacion"]["resultado_evaluacion"] == "requiere_revision"), ids[0])
        if st.session_state.get("bi_elegido") not in ids:
            st.session_state["bi_elegido"] = preferida
        id_ = st.selectbox("Movimiento a inspeccionar", ids, key="bi_elegido",
                           format_func=lambda k: f"{_nombre_movimiento(por_id[k])} · {por_id[k]['descripcion_original'] or 'Sin descripción'}")
        _evidencia(por_id[id_], datos)
    else:
        st.info("Ningún movimiento coincide con los filtros.")

    if informe.incidencias:
        with st.expander("Incidencias de la muestra" if laboratorio else "Incidencias del cierre"):
            for incidencia in informe.incidencias:
                st.text(incidencia.motivo)
