"""Componentes visuales de TESORIQ PRO."""
from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

_ASSETS = Path(__file__).parent / "assets"
_ESTILOS = _ASSETS / "tesoriq.css"
_LOGO = b64encode((_ASSETS / "tesoriq-logo.svg").read_bytes()).decode("ascii")
_IMAGEN_MARCA = f'<img src="data:image/svg+xml;base64,{_LOGO}" alt="">'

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
        f'<div class="tesoriq-marca">{_IMAGEN_MARCA}'
        '<div><span class="tesoriq-wordmark">TESORIQ <b>PRO</b></span>'
        '<span class="tesoriq-posicion">Financial Intelligence Platform</span></div></div>'
    )


def render_portada_acceso() -> None:
    st.html(
        f'<section class="tesoriq-portada">{_IMAGEN_MARCA}'
        '<div class="tesoriq-portada-texto">'
        '<span class="tesoriq-wordmark">TESORIQ <b>PRO</b></span>'
        '<span class="tesoriq-posicion">Financial Intelligence Platform</span>'
        '<h1>Tus finanzas.<br><em>Más inteligentes.</em></h1>'
        '</div></section>'
    )


def seccion_activa(destino: str) -> str:
    if destino in CONCILIACIONES:
        return "Conciliaciones"
    if destino in CONFIGURACION:
        return "Configuración"
    return next((seccion for seccion, ruta, _ in _NAVEGACION if destino == ruta), "Inicio")


def render_navegacion(destino: str, cambiar, *, historial_bi: bool = False) -> None:
    activa = seccion_activa(destino)
    with st.container(key="navegacion_tesoriq"):
        for indice, (seccion, ruta, icono) in enumerate(_NAVEGACION):
            pendiente = seccion in PROXIMAMENTE and not (historial_bi and seccion == "Inteligencia bancaria")
            etiqueta = f"{seccion} *Próximamente*" if pendiente else seccion
            st.button(
                etiqueta,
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


def render_pendientes(banco: int, mayor: int) -> None:
    maximo = max(banco, mayor, 1)
    filas = []
    for nombre, valor in (("Banco", banco), ("Mayor contable", mayor)):
        porcentaje = 100 * valor / maximo
        filas.append(
            '<div class="tesoriq-barra">'
            f'<div><span>{nombre}</span><strong>{valor}</strong></div>'
            f'<div class="tesoriq-pista" aria-hidden="true"><div style="width:{porcentaje:.1f}%"></div></div>'
            '</div>'
        )
    st.html(f'<div class="tesoriq-barras">{"".join(filas)}</div>')
