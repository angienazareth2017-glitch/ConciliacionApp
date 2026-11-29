"""Consulta de las tres modalidades con los archivos sintéticos del repositorio."""
from argparse import ArgumentParser
import json
from pathlib import Path

from .adaptadores.cierre import PerfilCierre
from .modelos import Alcance
from .piloto import Piloto
from .taxonomia import CATALOGO


_ETIQUETAS = {"sugerida": "Sugerida", "sin_clasificar": "Sin clasificar", "requiere_revision": "Requiere revisión"}


def main():
    parser = ArgumentParser(description="Banking Intelligence V0.1 con datos sintéticos del repositorio.")
    parser.add_argument("--modalidad", choices=("M1", "M2", "M3"), default="M2")
    parser.add_argument("--json", action="store_true", help="Muestra la procedencia, los vínculos y la evidencia completa.")
    args = parser.parse_args()
    fixtures = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "bi_v01"
    perfil = json.loads((fixtures / "perfil.json").read_text(encoding="utf-8"))
    alcance = Alcance(perfil["propietario_id"], perfil["cuenta_id"])
    piloto = Piloto(alcance, homologaciones=perfil["homologaciones"], cuentas_propias=perfil["cuentas_propias"])
    if args.modalidad == "M1":
        cierre = json.loads((fixtures / "cierre.json").read_text(encoding="utf-8"))
        piloto.cargar_cierre(cierre, alcance=alcance, id_cierre=perfil["id_cierre"],
                            perfil=PerfilCierre(tuple(perfil["ordinales_banco_contable"])))
    else:
        piloto.cargar_extracto((fixtures / "extracto.csv").read_bytes(), alcance=alcance, modalidad=args.modalidad)
        if args.modalidad == "M2":
            piloto.cargar_mayor((fixtures / "mayor.csv").read_bytes(), alcance=alcance)
    informe = piloto.informe()
    if args.json:
        print(informe.a_json())
        return
    control = informe.controles()
    print(f"Banking Intelligence V0.1 · {args.modalidad} · Una cuenta sintética en VES")
    print(f"{control['movimientos_resueltos']} movimientos · Control firmado: {control['total_firmado']:.2f} VES")
    for estado in control["por_estado"]:
        print(f"  {_ETIQUETAS[estado.estado]}: {estado.cantidad} · {estado.importe:.2f} VES")
    print()
    for m, c in zip(informe.movimientos, informe.clasificaciones):
        fila = m.original
        categoria = (" / ".join(CATALOGO[c.categoria_sugerida_id].ruta[-2:])
                     if c.categoria_sugerida_id else _ETIQUETAS[c.resultado_evaluacion])
        id_visible = fila.id_banco or fila.observacion.id_legado
        print(f"{id_visible} | {fila.importe:>9.2f} | {categoria} | {c.confianza}")


if __name__ == "__main__":
    main()
