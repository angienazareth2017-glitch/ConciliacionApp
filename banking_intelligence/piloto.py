"""Entrada pública del piloto local con controles decimales de lectura."""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
import json

from .adaptadores.cierre import PerfilCierre, preparar_cierre
from .adaptadores.csv_local import EXTRACTO_V01, MAYOR_V01, preparar_extracto, preparar_mayor
from .identidad import Registro
from .modelos import (
    VERSION, Alcance, Clasificacion, Incidencia, LineaMayor, Lote, Movimiento, Observacion,
    ResumenCierre, RevisionIdentidad, Vinculo, datos_json, sumar,
)
from .reglas import evaluar
from .taxonomia import CATALOGO, categoria_elegible
from .vinculos import vincular_mayor


@dataclass(frozen=True)
class TotalEstado:
    estado: str
    cantidad: int
    importe: Decimal


@dataclass(frozen=True)
class Informe:
    alcance: Alcance
    modalidades: tuple[str, ...]
    movimientos: tuple[Movimiento, ...]
    observaciones: tuple[Observacion, ...]
    lotes: tuple[Lote, ...]
    cierres: tuple[ResumenCierre, ...]
    evidencias_contables: tuple[LineaMayor, ...]
    vinculos: tuple[Vinculo, ...]
    clasificaciones: tuple[Clasificacion, ...]
    revisiones_identidad: tuple[RevisionIdentidad, ...]
    incidencias: tuple[Incidencia, ...]
    version: str = VERSION

    def controles(self) -> dict:
        valores = {m.movimiento_id: m.original.importe for m in self.movimientos}
        por_estado = defaultdict(list)
        for clasificacion in self.clasificaciones:
            por_estado[clasificacion.resultado_evaluacion].append(valores[clasificacion.movimiento_id])
        return {
            "movimientos_resueltos": len(valores),
            "total_firmado": sumar(valores.values()),
            "entradas": sumar(n for n in valores.values() if n > 0),
            "salidas": sumar(n for n in valores.values() if n < 0),
            "observaciones_en_revision": len(self.revisiones_identidad),
            "importe_en_revision": sumar(r.fila.importe for r in self.revisiones_identidad),
            "observaciones_bancarias": sum(o.lado == "banco" for o in self.observaciones),
            "observaciones_contables": sum(o.lado == "libros" for o in self.observaciones),
            "vinculos_contables_verificados": sum(v.estado == "verificado" and v.regla_vinculo_id != "V-REV"
                                                 for v in self.vinculos),
            "por_estado": tuple(TotalEstado(estado, len(por_estado[estado]), sumar(por_estado[estado]))
                                for estado in ("sugerida", "sin_clasificar", "requiere_revision")),
        }

    def como_dict(self) -> dict:
        salida = datos_json(self)
        salida["controles"] = datos_json(self.controles())
        vinculos_por_movimiento = defaultdict(list)
        for vinculo, dato in zip(self.vinculos, salida["vinculos"]):
            dato["cardinalidad"] = list(vinculo.cardinalidad)
            for id_ in vinculo.movimiento_ids:
                vinculos_por_movimiento[id_].append(vinculo.vinculo_id)
        clasificaciones = {}
        for clasificacion, dato in zip(self.clasificaciones, salida["clasificaciones"]):
            dato["estado_confirmacion"] = clasificacion.estado_confirmacion
            dato["etiquetas_agrupacion"] = list(CATALOGO[clasificacion.agrupacion_id].ruta)
            clasificaciones[clasificacion.movimiento_id] = dato
        for movimiento in salida["movimientos"]:
            original = movimiento.pop("original")
            movimiento.update({
                **datos_json(self.alcance),
                "id_banco": original["id_banco"],
                "id_banco_espacio": original["id_banco_espacio"],
                "fecha_operacion": original["fecha_operacion"],
                "fecha_valor": original["fecha_valor"],
                "moneda": original["moneda"],
                "importe": original["importe"],
                "descripcion_original": original["descripcion_original"],
                "referencia_original": original["referencia_original"],
                "estado_conciliacion": original["estado_conciliacion"],
                "vinculos_ids": vinculos_por_movimiento[movimiento["movimiento_id"]],
                "clasificacion": clasificaciones[movimiento["movimiento_id"]],
            })
        del salida["clasificaciones"]
        return salida

    def a_json(self) -> str:
        return json.dumps(self.como_dict(), ensure_ascii=False, indent=2, allow_nan=False)


class Piloto:
    """Ejecución aislada sobre una cuenta. El llamador suministra el alcance de confianza."""

    def __init__(self, alcance: Alcance, *, homologaciones=None, cuentas_propias=None, referencias_nomina=()):
        self._registro = Registro(alcance)
        self._homologaciones = dict(homologaciones or {})
        self._cuentas_propias = {cuenta: frozenset(comprobantes)
                                for cuenta, comprobantes in (cuentas_propias or {}).items()}
        self._referencias_nomina = frozenset(referencias_nomina)

    def cargar_extracto(self, contenido: bytes, *, alcance: Alcance, nombre="extracto.csv",
                        perfil=EXTRACTO_V01, modalidad="M3", correspondencias=()):
        if self._registro.acepta_alcance(alcance):
            self._registro.agregar(preparar_extracto(contenido, alcance, nombre, perfil=perfil, modalidad=modalidad),
                                   correspondencias)

    def cargar_mayor(self, contenido: bytes, *, alcance: Alcance, nombre="mayor.csv", perfil=MAYOR_V01):
        if self._registro.acepta_alcance(alcance):
            self._registro.agregar(preparar_mayor(contenido, alcance, nombre, perfil=perfil))

    def cargar_cierre(self, payload, *, alcance: Alcance, id_cierre: str, perfil=PerfilCierre(), correspondencias=()):
        if self._registro.acepta_alcance(alcance):
            self._registro.agregar(preparar_cierre(payload, alcance, id_cierre, perfil=perfil), correspondencias)

    def informe(self, *, grupos=(), confirmadas=None) -> Informe:
        r = self._registro
        vinculos, alertas = vincular_mayor(r.movimientos, r.mayor, grupos)
        vinculos_por_movimiento = defaultdict(list)
        for vinculo in vinculos:
            for id_ in vinculo.movimiento_ids:
                vinculos_por_movimiento[id_].append(vinculo)
        todos_vinculos = list(vinculos)
        clasificaciones = []
        incidencias = list(r.incidencias) + list(alertas)
        confirmaciones = dict(confirmadas or {})
        for id_, categoria in confirmaciones.items():
            mov = r.movimientos.get(id_)
            if not mov or not categoria_elegible(categoria, mov.original.importe):
                incidencias.append(Incidencia("confirmacion_invalida",
                                              "La confirmación del fixture está fuera de alcance o de la taxonomía."))
        for m in r.movimientos.values():
            id_ = m.movimiento_id
            confirmada = confirmaciones.get(id_)
            if confirmada and not categoria_elegible(confirmada, m.original.importe):
                confirmada = None
            resultado, reverso = evaluar(
                m, r.movimientos, vinculos_por_movimiento[id_], r.mayor, self._homologaciones,
                self._cuentas_propias, self._referencias_nomina, confirmada,
            )
            clasificaciones.append(resultado)
            if reverso:
                todos_vinculos.append(reverso)
        tipos = {l.tipo_fuente for l in r.lotes.values()}
        modos = ["M1"] if "cierre" in tipos else []
        if "mayor" in tipos:
            modos.append("M2")
        elif "extracto" in tipos:
            modos.append("M3")
        return Informe(
            r.alcance, tuple(modos), tuple(r.movimientos.values()), tuple(r.observaciones.values()),
            tuple(r.lotes.values()) + tuple(r.lotes_rechazados.values()), tuple(r.cierres.values()), tuple(r.mayor.values()),
            tuple({v.vinculo_id: v for v in todos_vinculos}.values()), tuple(clasificaciones),
            tuple(r.revisiones), tuple(incidencias),
        )
