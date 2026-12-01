"""Laboratorio Streamlit de solo lectura sobre los fixtures sintéticos de BI-03."""
from csv import DictReader, DictWriter
from io import StringIO
import json
from pathlib import Path

import streamlit as st

from banking_intelligence import Alcance, Informe, Piloto
from banking_intelligence.adaptadores.cierre import PerfilCierre
from vista_bi import render_resultados


_RAIZ = Path(__file__).resolve().parent
_FIXTURES = _RAIZ / "tests" / "fixtures" / "bi_v01"
_MODALIDADES = {
    "M1": ("Cierre histórico", "Movimientos normalizados de un cierre sintético."),
    "M2": ("Extracto + mayor", "Extracto bancario y mayor analítico como evidencia contable."),
    "M3": ("Solo extracto", "Extracto bancario y señales disponibles en el banco."),
}


def _subconjunto_banco(contenido: bytes) -> bytes:
    """Reproduce T08 con la fila BN-001 del extracto sintético."""
    filas = DictReader(StringIO(contenido.decode("utf-8")))
    salida = StringIO(newline="")
    escritor = DictWriter(salida, fieldnames=filas.fieldnames, lineterminator="\n")
    escritor.writeheader()
    escritor.writerow(next(fila for fila in filas if fila["IdBanco"] == "BN-001"))
    return salida.getvalue().encode("utf-8")


def ejecutar_muestra(modo: str, identidad: bool = False) -> Informe:
    perfil = json.loads((_FIXTURES / "perfil.json").read_text(encoding="utf-8"))
    alcance = Alcance(perfil["propietario_id"], perfil["cuenta_id"])
    piloto = Piloto(alcance, homologaciones=perfil["homologaciones"], cuentas_propias=perfil["cuentas_propias"])
    if modo == "M1":
        cierre = json.loads((_FIXTURES / "cierre.json").read_text(encoding="utf-8"))
        piloto.cargar_cierre(cierre, alcance=alcance, id_cierre=perfil["id_cierre"],
                            perfil=PerfilCierre(tuple(perfil["ordinales_banco_contable"])))
        if identidad:
            piloto.cargar_extracto(_subconjunto_banco((_FIXTURES / "extracto.csv").read_bytes()),
                                   alcance=alcance, nombre="extracto.csv · fila BN-001")
    elif modo in {"M2", "M3"}:
        piloto.cargar_extracto((_FIXTURES / "extracto.csv").read_bytes(), alcance=alcance, modalidad=modo)
        if modo == "M2":
            piloto.cargar_mayor((_FIXTURES / "mayor.csv").read_bytes(), alcance=alcance)
    else:
        raise ValueError("Modalidad fuera del laboratorio.")
    return piloto.informe()


def main() -> None:
    st.set_page_config(page_title="Banking Intelligence · TESORIQ PRO", layout="wide",
                       initial_sidebar_state="auto")
    st.html(_RAIZ / "assets" / "bi_lab.css")
    with st.sidebar, st.container(key="bi_lateral"):
        st.html(
            '<div class="bi-marca"><div class="bi-firma"><span class="bi-logo">'
            '<img src="app/static/bi_lab/logo-tesoriq.jpg" alt="TESORIQ"></span>'
            '<span class="bi-edicion">PRO</span></div><p>Financial Intelligence Platform</p></div>'
        )
        modo = st.radio("Modalidad de análisis", tuple(_MODALIDADES), index=1,
                        format_func=lambda m: f"{m} · {_MODALIDADES[m][0]}", key="bi_modalidad")
        st.caption(_MODALIDADES[modo][1])
        ejemplo = modo == "M1" and st.checkbox("Ejemplo de solapamiento (T08)", key="bi_solapamiento",
                                               help="Agrega la fila BN-001 del extracto sintético al cierre.")
        st.html(
            '<div class="bi-scope"><strong>CTA-SIM-01 · VES</strong>'
            '<small>Una cuenta de ejemplo. Los datos se mantienen en memoria.</small></div>'
        )

    informe = ejecutar_muestra(modo, ejemplo)
    st.html(
        '<header class="bi-hero"><div><h1>Banking Intelligence</h1>'
        f'<p>{modo} · {_MODALIDADES[modo][0]}. Consulta los movimientos y la evidencia de cada sugerencia.</p></div>'
        '<span class="bi-insignia">Laboratorio sintético · Solo lectura</span></header>'
    )
    render_resultados(informe, laboratorio=True, ayuda_solapamiento=modo == "M1" and not ejemplo)


if __name__ == "__main__":
    main()
