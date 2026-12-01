"""Catálogo aprobado de cuatro niveles para el piloto."""
from dataclasses import dataclass
from types import MappingProxyType

from .modelos import VERSION


@dataclass(frozen=True)
class Categoria:
    codigo: str
    naturaleza: str
    actividad: str
    categoria: str
    subcategoria: str
    version: str = VERSION

    @property
    def ruta(self) -> tuple[str, str, str, str]:
        return self.naturaleza, self.actividad, self.categoria, self.subcategoria


_NATURALEZAS = {"ENT": "Entrada", "SAL": "Salida"}
_ACTIVIDADES = {
    "OPE": "Operación", "INV": "Inversión", "FIN": "Financiamiento",
    "INT": "Movimientos internos", "ESP": "Especiales", "SCL": "Sin clasificar",
}
_CATEGORIAS = {
    "COB": "Cobros", "PAG": "Pagos operativos", "PER": "Personal", "TRI": "Tributos y aportes",
    "GSB": "Gastos bancarios", "ACT": "Activos e inversiones", "DEU": "Deuda",
    "GFI": "Gastos financieros", "REN": "Rendimientos bancarios", "TRA": "Traspaso propio",
    "AJU": "Ajustes bancarios", "SCL": "Sin clasificar",
}
_SUBCATEGORIAS = {
    "ENT.OPE.COB.CLI": "Cobranza a clientes",
    "SAL.OPE.PAG.PRO": "Proveedores",
    "SAL.OPE.PER.NOM": "Nómina",
    "SAL.OPE.TRI.FIS": "Impuestos fiscales",
    "SAL.OPE.TRI.PAR": "Aportes parafiscales",
    "SAL.OPE.GSB.COM": "Comisiones y servicios bancarios",
    "SAL.INV.ACT.CPA": "Adquisición de activos",
    "ENT.INV.ACT.VTA": "Venta de activos",
    "ENT.FIN.DEU.DES": "Desembolso de préstamo",
    "SAL.FIN.DEU.CAP": "Pago de capital",
    "SAL.FIN.GFI.INT": "Intereses de deuda",
    "SAL.FIN.GFI.COM": "Comisión de financiamiento",
    "ENT.ESP.REN.INT": "Abono de intereses bancarios",
    "ENT.INT.TRA.REC": "Recibido",
    "SAL.INT.TRA.ENV": "Enviado",
    "ENT.ESP.AJU.REV": "Reverso de una salida",
    "SAL.ESP.AJU.REV": "Reverso de una entrada",
    "ENT.ESP.AJU.REI": "Devolución o reintegro",
    "ENT.SCL.SCL.SCL": "Evidencia insuficiente o por revisar",
    "SAL.SCL.SCL.SCL": "Evidencia insuficiente o por revisar",
}


def _categoria(codigo, subcategoria) -> Categoria:
    naturaleza, actividad, categoria, _ = codigo.split(".")
    return Categoria(codigo, _NATURALEZAS[naturaleza], _ACTIVIDADES[actividad], _CATEGORIAS[categoria], subcategoria)


CATALOGO = MappingProxyType({codigo: _categoria(codigo, nombre) for codigo, nombre in _SUBCATEGORIAS.items()})


def naturaleza(importe):
    return "ENT" if importe > 0 else "SAL"


def categoria_elegible(codigo, importe):
    return codigo in CATALOGO and codigo.startswith(naturaleza(importe) + ".") and ".SCL." not in codigo
