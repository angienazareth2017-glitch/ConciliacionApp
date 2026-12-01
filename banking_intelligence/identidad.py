"""Registro temporal de observaciones y resolución conservadora de identidades."""
from collections import defaultdict
from dataclasses import replace

from .modelos import Alcance, Carga, Correspondencia, Incidencia, Movimiento, RevisionIdentidad, identificador


class Registro:
    def __init__(self, alcance: Alcance):
        self.alcance = alcance
        self.lotes = {}
        self.lotes_rechazados = {}
        self.observaciones = {}
        self.movimientos = {}
        self.mayor = {}
        self.cierres = {}
        self.revisiones = []
        self.incidencias = []
        self._por_control = defaultdict(list)
        self._por_nativo = {}
        self._por_observacion = {}

    def agregar(self, carga: Carga, correspondencias: tuple[Correspondencia, ...] = ()) -> None:
        lote = carga.lote
        if not self.acepta_alcance(lote.alcance) or any(not self.acepta_alcance(e.alcance) for e in carga.mayor):
            return
        anterior = self.lotes.get(lote.lote_id)
        if anterior:
            actual = lote.perfil_id, lote.perfil_version, lote.huella_mapeo
            previo = anterior.perfil_id, anterior.perfil_version, anterior.huella_mapeo
            if previo != actual:
                self._incidencia(Incidencia("mapeo_en_conflicto", "La fuente ya tiene un perfil o mapeo distinto.",
                                            (lote.lote_id,)))
            elif carga.resumen:
                self.cierres[carga.resumen.id_cierre] = carga.resumen
            return
        if lote.estado == "rechazado":
            clave = lote.lote_id, lote.perfil_id, lote.perfil_version, lote.huella_mapeo
            self.lotes_rechazados.setdefault(clave, lote)
            for incidencia in carga.incidencias:
                self._incidencia(incidencia)
            return

        self.lotes[lote.lote_id] = lote
        self.observaciones.update((o.observacion_id, o) for o in carga.observaciones)
        self.incidencias.extend(carga.incidencias)
        if carga.resumen:
            self.cierres[carga.resumen.id_cierre] = carga.resumen

        atribuciones = defaultdict(list)
        for vinculada in correspondencias:
            atribuciones[vinculada.observacion_nueva_id].append(vinculada)
        for fila in carga.banco:
            self._incorporar(fila, lote, carga.ids_repetidos, atribuciones[fila.observacion.observacion_id])
        for linea in carga.mayor:
            id_ = linea.evidencia_contable_id
            existente = self.mayor.get(id_)
            if existente:
                ids = tuple(dict.fromkeys(existente.observaciones_ids + linea.observaciones_ids))
                linea = replace(existente, observaciones_ids=ids)
            self.mayor[id_] = linea

    def acepta_alcance(self, alcance):
        if alcance == self.alcance:
            return True
        self._incidencia(Incidencia("alcance_incompatible", "El lote queda fuera del propietario o cuenta de la sesión."))
        return False

    def _incidencia(self, incidencia):
        if incidencia not in self.incidencias:
            self.incidencias.append(incidencia)

    def _revision(self, fila, codigo, motivo, candidatos=()):
        localizadores = (fila.observacion.observacion_id,) + tuple(
            self.movimientos[id_].original.observacion.observacion_id for id_ in candidatos
        )
        incidencia = Incidencia(codigo, motivo, localizadores, fila.moneda)
        self.revisiones.append(RevisionIdentidad(fila, incidencia, tuple(candidatos)))

    def _incorporar(self, fila, lote, repetidos, atribuciones):
        nativo = fila.clave_bancaria
        previo = self._por_nativo.get(nativo)
        if nativo and fila.id_banco in repetidos:
            self._revision(fila, "id_banco_repetido", "El ID bancario aparece más de una vez en el lote.",
                           (previo,) if previo else ())
            return
        destinos = tuple(dict.fromkeys(
            self._por_observacion.get(a.observacion_anterior_id)
            if a.alcance == self.alcance else None for a in atribuciones
        ))
        if atribuciones and (len(destinos) != 1 or not destinos[0] or (previo and previo != destinos[0])):
            self._revision(fila, "correspondencia_invalida",
                           "La correspondencia no acredita un único movimiento anterior del mismo alcance.",
                           tuple(id_ for id_ in destinos if id_))
            return

        destino = previo or (destinos[0] if destinos else None)
        if destino:
            movimiento = self.movimientos[destino]
            if movimiento.original.control != fila.control or self._nativo_distinto(nativo, movimiento):
                self._revision(fila, "identidad_contradictoria",
                               f"Datos de control distintos: {movimiento.original.control!r} y {fila.control!r}, o ID incompatible.",
                               (destino,))
                return
            if not previo and all(self.observaciones[id_].lote_id == lote.lote_id for id_ in movimiento.observaciones_ids):
                self._revision(fila, "correspondencia_invalida", "La correspondencia requiere dos fuentes distintas.", (destino,))
                return
            nuevos_ids = tuple(dict.fromkeys(movimiento.identificadores_banco + ((nativo,) if nativo else ())))
            self._guardar(replace(movimiento, observaciones_ids=movimiento.observaciones_ids +
                                  (fila.observacion.observacion_id,), identificadores_banco=nuevos_ids), fila)
            return

        candidatos = tuple(
            id_ for id_ in self._por_control[fila.control]
            if self.movimientos[id_].original.observacion.lote_id != lote.lote_id
            and not self._nativo_distinto(nativo, self.movimientos[id_])
        )
        if candidatos:
            self._revision(fila, "identidad_ambigua",
                           "Fecha, moneda e importe coinciden. Verifique las referencias y descripciones de las fuentes.",
                           candidatos)
            return
        clave = ("id_banco", *nativo) if nativo else ("observacion", fila.observacion.observacion_id)
        id_ = identificador("movimiento", self.alcance.clave, clave)
        self._guardar(Movimiento(id_, self.alcance, fila, lote.tipo_fuente,
                                 (fila.observacion.observacion_id,), (nativo,) if nativo else ()), fila)
        self._por_control[fila.control].append(id_)

    def _guardar(self, movimiento, fila):
        id_ = movimiento.movimiento_id
        self.movimientos[id_] = movimiento
        self._por_observacion[fila.observacion.observacion_id] = id_
        if fila.clave_bancaria:
            self._por_nativo[fila.clave_bancaria] = id_

    @staticmethod
    def _nativo_distinto(nativo, movimiento):
        return bool(nativo and any(espacio == nativo[0] and id_ != nativo[1]
                                   for espacio, id_ in movimiento.identificadores_banco))
