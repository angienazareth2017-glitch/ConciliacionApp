"""Componentes visuales de TESORIQ PRO."""
from html import escape
from pathlib import Path

import streamlit as st

_ASSETS = Path(__file__).parent / "assets"
_ESTILOS = _ASSETS / "tesoriq.css"
_LOGO = "app/static/tesoriq-logo-oficial.jpg"
_MARCA = f'<span class="tesoriq-logo"><img src="{_LOGO}" alt="TESORIQ"></span>'

PROXIMAMENTE = ("Inteligencia bancaria", "Flujo de efectivo", "Tesorería", "Gastos bancarios", "Proyecciones", "Auditoría")
CONCILIACIONES = ("Importar", "Conciliación", "Reglas", "Partidas pendientes")
TASAS = "Gestión de Tasas BCV / Multidivisa"
CONFIGURACION = ("Bancos y Cuentas", TASAS, "Estados de cuenta", "Usuarios")
_NAVEGACION = (
    ("Inicio", "Dashboard", "dashboard"),
    ("Conciliaciones", "Conciliación", "sync_alt"),
    ("Inteligencia bancaria", "Inteligencia bancaria", "sell"),
    ("Flujo de efectivo", "Flujo de efectivo", "monitoring"),
    ("Tesorería", "Tesorería", "account_balance_wallet"),
    ("Gastos bancarios", "Gastos bancarios", "account_balance"),
    ("Proyecciones", "Proyecciones", "event"),
    ("Reportes", "Historial", "description"),
    ("Auditoría", "Auditoría", "verified_user"),
    ("Configuración", "Bancos y Cuentas", "settings"),
)


def cargar_estilos() -> None:
    st.html(_ESTILOS)


def render_marca() -> None:
    st.html(
        f'<div class="tesoriq-marca">{_MARCA}'
        '<span class="tesoriq-edicion">PRO</span>'
        '<small>Financial Intelligence Platform</small></div>'
    )


def render_portada_acceso() -> None:
    st.html(
        '<section class="tesoriq-portada">'
        f'<div class="tesoriq-firma">{_MARCA}<span class="tesoriq-edicion">PRO</span></div>'
        '<div class="tesoriq-portada-texto">'
        '<p>Financial Intelligence Platform</p>'
        '<h1>Tus finanzas.<br><em>Más inteligentes.</em></h1>'
        '</div></section>'
    )


def render_pie_acceso() -> None:
    st.html('<footer class="tesoriq-pie">TESORIQ PRO</footer>')


def render_perfil(nombre: str, rol: str) -> None:
    iniciales = "".join(palabra[0] for palabra in nombre.split()[:2]).upper() or "T"
    perfil = "Administrador" if rol == "admin" else "Usuario"
    st.html(
        '<div class="tesoriq-perfil">'
        f'<span class="tesoriq-avatar" aria-hidden="true">{escape(iniciales)}</span>'
        f'<div><strong>{escape(nombre)}</strong><small>{perfil}</small></div></div>'
    )


def seccion_activa(destino: str) -> str:
    if destino in CONCILIACIONES:
        return "Conciliaciones"
    if destino in CONFIGURACION:
        return "Configuración"
    return next((seccion for seccion, ruta, _ in _NAVEGACION if destino == ruta), "Inicio")


def render_navegacion(destino: str, cambiar) -> None:
    activa = seccion_activa(destino)
    with st.container(key="navegacion_tesoriq"):
        for futuros, titulo in ((False, "Módulos"), (True, "Próximamente")):
            clave = "nav_futura_tesoriq" if futuros else "nav_activa_tesoriq"
            with st.container(key=clave):
                st.html(f'<h2 class="tesoriq-grupo-nav">{titulo}</h2>')
                for indice, (seccion, ruta, icono) in enumerate(_NAVEGACION):
                    if (seccion in PROXIMAMENTE) == futuros:
                        st.button(
                            seccion,
                            icon=f":material/{icono}:",
                            key=f"nav_tesoriq_{indice}",
                            type="primary" if activa == seccion else "tertiary",
                            width="stretch",
                            on_click=cambiar,
                            args=(ruta,),
                        )


def render_encabezado(destino: str, nombre: str) -> None:
    st.html(
        '<header class="tesoriq-encabezado">'
        f'<div><span>Espacio financiero</span><strong>{escape(seccion_activa(destino))}</strong></div>'
        f'<div class="tesoriq-cuenta"><span>Cuenta individual</span><strong>{escape(nombre)}</strong></div>'
        '</header>'
    )


def render_subnavegacion(destino: str, cambiar, es_admin: bool) -> None:
    if destino in CONCILIACIONES:
        opciones = CONCILIACIONES
    elif destino in CONFIGURACION:
        opciones = CONFIGURACION if es_admin else CONFIGURACION[:-1]
    else:
        return

    etiquetas = {TASAS: "Tasas BCV"}
    with st.container(key="subnavegacion_tesoriq"):
        for columna, ruta in zip(st.columns(len(opciones), gap="small"), opciones):
            columna.button(
                etiquetas.get(ruta, ruta),
                help="Próximamente" if ruta == "Estados de cuenta" else None,
                key=f"subnav_tesoriq_{ruta}",
                type="primary" if destino == ruta else "secondary",
                width="stretch",
                on_click=cambiar,
                args=(ruta,),
            )


def render_banner(titulo: str, subtitulo: str) -> None:
    st.html(
        '<section class="tesoriq-banner">'
        f'<h1>{escape(titulo)}</h1><p>{escape(subtitulo)}</p></section>'
    )


def render_kpi_card(etiqueta: str, valor: object, origen: str | None = None) -> None:
    fuente = f'<small>{escape(origen)}</small>' if origen else ""
    st.html(
        '<div class="tesoriq-kpi-card">'
        f'<span>{escape(etiqueta)}</span><strong>{escape(str(valor))}</strong>{fuente}</div>'
    )


def render_inicio() -> None:
    st.html(
        '<section class="tesoriq-inicio">'
        '<h1>Resumen financiero</h1>'
        '<p>Consulta tus conciliaciones y revisa las partidas por conciliar.</p></section>'
    )


def _formatear_conteo(valor: object) -> str:
    return f"{valor:,}".replace(",", ".") if type(valor) is int else str(valor)


def render_indicadores(indicadores: tuple[tuple[str, object, str, str, str], ...]) -> None:
    tarjetas = []
    for etiqueta, valor, origen, icono, tono in indicadores:
        cifra = _formatear_conteo(valor)
        clase = tono if type(valor) is int and valor > 0 else "neutral"
        tarjetas.append(
            f'<div class="tesoriq-indicador tesoriq-indicador--{clase}">'
            f'<dt><span class="tesoriq-icono" aria-hidden="true">{icono}</span>{escape(etiqueta)}</dt>'
            f'<dd><strong>{escape(cifra)}</strong><small>{escape(origen)}</small></dd></div>'
        )
    st.html(f'<dl class="tesoriq-indicadores" aria-label="Indicadores de conciliación">{"".join(tarjetas)}</dl>')


def render_cierre_reciente(registro: dict) -> None:
    etiqueta = escape(str(registro.get("etiqueta", "Conciliación")))
    fecha = escape(str(registro.get("fecha_cierre", "Sin fecha")))
    datos = " · ".join(
        f'{nombre}: {escape(_formatear_conteo(registro.get(campo, "—")))}'
        for nombre, campo in (("Pares", "pares_cerrados"), ("Banco", "banco_pendiente"), ("Mayor", "libros_pendiente"))
    )
    st.html(
        '<div class="tesoriq-cierre">'
        '<span class="tesoriq-icono" aria-hidden="true">description</span>'
        f'<div><strong>{etiqueta}</strong><small>{fecha}</small><small>{datos}</small></div></div>'
    )


def render_pendientes(banco: int, mayor: int) -> None:
    total = banco + mayor
    if not total:
        st.caption("Sin partidas pendientes en esta conciliación.")
        return
    filas = []
    for nombre, valor in (("Banco", banco), ("Mayor contable", mayor)):
        porcentaje = 100 * valor / total
        cantidad = _formatear_conteo(valor)
        filas.append(
            '<div class="tesoriq-barra">'
            f'<div><span>{nombre}</span><strong>{cantidad}</strong></div>'
            f'<div class="tesoriq-pista" aria-hidden="true"><div style="width:{porcentaje:.1f}%"></div></div>'
            '</div>'
        )
    st.html(f'<div class="tesoriq-barras">{"".join(filas)}</div>')
