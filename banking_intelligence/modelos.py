"""Contratos de lectura del piloto Banking Intelligence V0.1."""
from dataclasses import dataclass, field, fields, is_dataclass
from datetime import date
from decimal import Decimal, localcontext
from hashlib import sha256
import json
from types import MappingProxyType
from typing import Mapping
from uuid import UUID, uuid5


VERSION = "0.1"
_ESPACIO = UUID("705bb62e-4c25-532b-8602-84faca2cae71")
CERO = Decimal("0.00")
ESTADOS_CONCILIACION = frozenset(("sin_evaluar", "pendiente", "conciliado", "revertido", "desconocido"))


def json_canonico(valor) -> bytes:
    return json.dumps(valor, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def huella(contenido: bytes) -> str:
    return sha256(contenido).hexdigest()


def identificador(*clave) -> str:
    return str(uuid5(_ESPACIO, json_canonico((VERSION, *clave)).decode("utf-8")))


def congelar(valor):
    """Copia los datos de entrada para que el resultado no comparta estado mutable."""
    if isinstance(valor, Mapping):
        return MappingProxyType({k: congelar(v) for k, v in valor.items()})
    if isinstance(valor, (list, tuple)):
        return tuple(congelar(v) for v in valor)
    return valor


def datos_json(valor):
    """Representación pública. Los bytes de entrada se consultan por separado."""
    if is_dataclass(valor):
        return {f.name: datos_json(getattr(valor, f.name)) for f in fields(valor) if f.repr}
    if isinstance(valor, Mapping):
        return {k: datos_json(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [datos_json(item) for item in valor]
    if isinstance(valor, Decimal):
        return format(valor, "f")
    if isinstance(valor, date):
        return valor.isoformat()
    return valor


def sumar(importes) -> Decimal:
    valores = tuple(importes)
    if not valores:
        return CERO
    with localcontext() as ctx:
        ctx.prec = max(len(i.as_tuple().digits) for i in valores) + len(str(len(valores))) + 2
        return sum(valores, CERO)


@dataclass(frozen=True)
class Alcance:
    propietario_id: str
    cuenta_id: str
    empresa_id: str | None = None
    moneda: str = "VES"
    contexto_version: str = VERSION

    def __post_init__(self):
        if not self.propietario_id.strip() or not self.cuenta_id.strip() or self.moneda != "VES":
            raise ValueError("El piloto requiere un propietario y una cuenta en VES.")

    @property
    def clave(self) -> tuple:
        return self.propietario_id, self.empresa_id, self.cuenta_id, self.moneda, self.contexto_version


@dataclass(frozen=True)
class Lote:
    lote_id: str
    alcance: Alcance
    tipo_fuente: str
    modalidad: str
    sha256_fuente: str
    perfil_id: str
    perfil_version: str
    huella_mapeo: str
    nombre_visible: str
    contenido: bytes = field(repr=False)
    id_cierre: str | None = None
    estado: str = "aceptado"


@dataclass(frozen=True)
class Observacion:
    observacion_id: str
    lote_id: str
    lado: str
    ordinal: int
    registro_original: Mapping
    calidad: str
    campos_faltantes: tuple[str, ...] = ()
    fila_fisica: tuple[int, int] | None = None
    hoja: str | None = None
    id_legado: str | None = None


@dataclass(frozen=True)
class Incidencia:
    codigo: str
    motivo: str
    localizadores: tuple[str, ...] = ()
    moneda: str | None = None


@dataclass(frozen=True)
class FilaBancaria:
    observacion: Observacion
    fecha_operacion: date
    moneda: str
    importe: Decimal
    descripcion_original: str | None
    referencia_original: str | None
    id_banco: str | None = None
    id_banco_espacio: str | None = None
    fecha_valor: date | None = None
    contraparte: str | None = None
    comprobante: str | None = None
    reversa_de: str | None = None
    estado_conciliacion: str = "sin_evaluar"

    @property
    def control(self) -> tuple:
        return self.moneda, self.fecha_operacion.isoformat(), format(self.importe, ".2f")

    @property
    def clave_bancaria(self) -> tuple[str, str] | None:
        if self.id_banco_espacio and self.id_banco and self.id_banco.strip():
            return self.id_banco_espacio, self.id_banco
        return None


@dataclass(frozen=True)
class Movimiento:
    movimiento_id: str
    alcance: Alcance
    original: FilaBancaria
    origen_primario: str
    observaciones_ids: tuple[str, ...]
    identificadores_banco: tuple[tuple[str, str], ...] = ()
    estado_identidad: str = field(default="resuelta", init=False)


@dataclass(frozen=True)
class LineaMayor:
    evidencia_contable_id: str
    alcance: Alcance
    observaciones_ids: tuple[str, ...]
    asiento_id: str | None
    linea_id: str | None
    fecha: date
    moneda: str
    importe: Decimal
    rol: str
    cuenta_contable: str | None
    referencia_banco: str | None
    anulado: bool
    importe_comparable_ves: Decimal | None


@dataclass(frozen=True)
class ResumenCierre:
    id_cierre: str
    estado: str
    datos: Mapping


@dataclass(frozen=True)
class Carga:
    lote: Lote
    observaciones: tuple[Observacion, ...] = ()
    banco: tuple[FilaBancaria, ...] = ()
    mayor: tuple[LineaMayor, ...] = ()
    incidencias: tuple[Incidencia, ...] = ()
    ids_repetidos: frozenset[str] = frozenset()
    resumen: ResumenCierre | None = None


@dataclass(frozen=True)
class Correspondencia:
    """Atribución auditada entre dos observaciones de versiones concretas."""
    alcance: Alcance
    observacion_anterior_id: str
    observacion_nueva_id: str


@dataclass(frozen=True)
class RevisionIdentidad:
    fila: FilaBancaria
    motivo: Incidencia
    candidatos: tuple[str, ...] = ()
    estado_identidad: str = field(default="requiere_revision", init=False)


@dataclass(frozen=True)
class GrupoExplicito:
    movimiento_ids: tuple[str, ...]
    evidencia_ids: tuple[str, ...]
    atribuciones: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Vinculo:
    vinculo_id: str
    movimiento_ids: tuple[str, ...]
    evidencia_ids: tuple[str, ...]
    regla_vinculo_id: str
    estado: str
    causas: tuple[Incidencia, ...] = ()
    atribuciones: tuple[tuple[str, str], ...] = ()
    version: str = VERSION

    @property
    def cardinalidad(self) -> tuple[int, int]:
        return len(self.movimiento_ids), len(self.evidencia_ids)


@dataclass(frozen=True)
class Evidencia:
    fuente: str
    campo: str
    senal: str
    explicacion: str
    regla_id: str
    observacion_id: str | None = None
    vinculo_id: str | None = None


@dataclass(frozen=True)
class Clasificacion:
    movimiento_id: str
    resultado_evaluacion: str
    confianza: str
    regla_id: str | None
    categoria_sugerida_id: str | None
    categoria_confirmada_id: str | None
    agrupacion_id: str
    evidencias: tuple[Evidencia, ...] = ()
    incidencias: tuple[Incidencia, ...] = ()
    regla_version: str = VERSION
    taxonomia_version: str = VERSION

    @property
    def estado_confirmacion(self) -> str:
        return "confirmada" if self.categoria_confirmada_id else "sin_confirmacion"
