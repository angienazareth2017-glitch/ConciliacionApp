"""Casos T01–T24 del contrato BI-02. Todos los datos son sintéticos."""
from copy import deepcopy
import csv
from dataclasses import replace
from decimal import Decimal
from io import StringIO
import json
from pathlib import Path
import socket
import unittest
from unittest.mock import patch

from banking_intelligence import Alcance, Correspondencia, GrupoExplicito, Piloto
from banking_intelligence.adaptadores.cierre import PerfilCierre
from banking_intelligence.adaptadores.csv_local import EXTRACTO_V01, preparar_extracto
from banking_intelligence.taxonomia import CATALOGO


FIXTURES = Path(__file__).parent / "fixtures" / "bi_v01"
B = (FIXTURES / "extracto.csv").read_bytes()
M = (FIXTURES / "mayor.csv").read_bytes()
PERFIL = json.loads((FIXTURES / "perfil.json").read_text(encoding="utf-8"))
A = Alcance(PERFIL["propietario_id"], PERFIL["cuenta_id"])
ID_CIERRE = PERFIL["id_cierre"]
C = json.loads((FIXTURES / "cierre.json").read_text(encoding="utf-8"))
PERFIL_CIERRE = PerfilCierre(tuple(PERFIL["ordinales_banco_contable"]))

ORACULO_M3 = (
    ("BN-001", None, "baja", "R-NULA"),
    ("BN-002", "SAL.OPE.GSB.COM", "media", "R-COM"),
    ("BN-003", "SAL.OPE.TRI.FIS", "media", "R-IMP"),
    ("BN-004", "SAL.OPE.PER.NOM", "media", "R-NOM"),
    ("BN-005", "SAL.INT.TRA.ENV", "alta", "R-TRP"),
    ("BN-006", None, "baja", "R-NULA"),
    ("BN-007", None, "baja", "R-NULA"),
    ("BN-008", "SAL.OPE.PER.NOM", "media", "R-NOM"),
    ("BN-009", "ENT.ESP.AJU.REV", "alta", "R-REV"),
    ("BN-010", "ENT.FIN.DEU.DES", "media", "R-DEU"),
    ("BN-011", "SAL.INV.ACT.CPA", "media", "R-INV"),
    ("BN-012", "SAL.FIN.GFI.COM", "media", "R-GFI"),
)
ORACULO_M2 = dict((id_, (categoria, confianza, regla)) for id_, categoria, confianza, regla in ORACULO_M3)
ORACULO_M2["BN-001"] = ("ENT.OPE.COB.CLI", "alta", "R-CTB")
ORACULO_M2["BN-008"] = (None, "baja", None)


def leer_csv(contenido):
    lector = csv.DictReader(StringIO(contenido.decode("utf-8")))
    return lector.fieldnames, list(lector)


def crear_csv(campos, filas):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=campos, lineterminator="\n")
    writer.writeheader()
    writer.writerows(filas)
    return stream.getvalue().encode("utf-8")


def extracto(*ids, **cambios):
    campos, filas = leer_csv(B)
    return crear_csv(campos, [dict(f, **cambios) for f in filas if f["IdBanco"] in ids])


def modificar_mayor(cambiar):
    encabezado, filas = leer_csv(M)
    for fila in filas:
        cambiar(fila)
    return crear_csv(encabezado, filas)


class BankingIntelligenceTest(unittest.TestCase):
    def piloto(self, **config):
        datos = dict(homologaciones=PERFIL["homologaciones"], cuentas_propias=PERFIL["cuentas_propias"])
        datos.update(config)
        return Piloto(A, **datos)

    def cierre(self, piloto, payload=C, **opciones):
        config = dict(alcance=A, id_cierre=ID_CIERRE, perfil=PERFIL_CIERRE)
        config.update(opciones)
        piloto.cargar_cierre(payload, **config)
        return piloto.informe()

    def m3(self, datos=B, **opciones):
        piloto = self.piloto(**opciones)
        piloto.cargar_extracto(datos, alcance=A)
        return piloto

    @staticmethod
    def clasificacion(informe, id_fila):
        for m, categoria in zip(informe.movimientos, informe.clasificaciones):
            if id_fila in (m.original.id_banco, m.original.observacion.id_legado):
                return m, categoria
        raise AssertionError(f"No se encontró {id_fila}")

    def verificar_control(self, informe, cantidad, firmado, entradas, salidas, estados):
        c = informe.controles()
        self.assertEqual(c["movimientos_resueltos"], cantidad)
        self.assertEqual(c["total_firmado"], Decimal(firmado))
        self.assertEqual(c["entradas"], Decimal(entradas))
        self.assertEqual(c["salidas"], Decimal(salidas))
        self.assertEqual([(e.cantidad, e.importe) for e in c["por_estado"]],
                         [(n, Decimal(monto)) for n, monto in estados])
        self.assertEqual(sum(e.importe for e in c["por_estado"]), c["total_firmado"])

    def test_t01_reusar_un_cierre(self):
        original = deepcopy(C)
        informe = self.cierre(self.piloto(), original)
        self.verificar_control(informe, 4, "785.00", "1000.00", "-215.00",
                               [(1, "-15.00"), (3, "800.00"), (0, "0.00")])
        self.assertEqual(original, C)
        self.assertEqual(informe.modalidades, ("M1",))
        self.assertEqual(informe.controles()["observaciones_contables"], 1)
        self.assertEqual(informe.controles()["vinculos_contables_verificados"], 1)
        self.assertEqual(self.clasificacion(informe, "B-00002")[1].categoria_sugerida_id, "SAL.OPE.GSB.COM")
        self.assertEqual(self.clasificacion(informe, "B-00002")[1].confianza, "media")
        for ordinal, movimiento in enumerate(informe.movimientos, 1):
            fila = movimiento.original
            obs = fila.observacion
            self.assertEqual(obs.ordinal, ordinal)
            self.assertEqual(obs.id_legado, f"B-{ordinal:05}")
            self.assertEqual(obs.registro_original, C["movs_banco_raw"][ordinal - 1])
            self.assertEqual(obs.calidad, "historica_normalizada")
            self.assertIn("archivo_original", obs.campos_faltantes)
            self.assertIsNone(obs.hoja)
            self.assertIsNone(obs.fila_fisica)
            self.assertEqual(fila.estado_conciliacion, "desconocido")

    def test_t02_cierre_solo_resumen(self):
        for variante in ("ausente", "vacio"):
            with self.subTest(variante=variante):
                resumen = deepcopy(C)
                if variante == "ausente":
                    del resumen["movs_banco_raw"]
                else:
                    resumen["movs_banco_raw"] = []
                informe = self.cierre(self.piloto(), resumen)
                self.assertFalse(informe.movimientos)
                self.assertEqual(informe.cierres[0].datos["etiqueta"], C["etiqueta"])
                self.assertEqual(informe.cierres[0].datos["pares_cerrados"], C["pares_cerrados"])
                self.assertEqual(informe.cierres[0].estado, "sin_detalle")
                self.assertIn("cierre_sin_detalle", {a.codigo for a in informe.incidencias})

    def test_t03_extracto_y_mayor(self):
        p = self.piloto()
        p.cargar_extracto(B, alcance=A, modalidad="M2")
        p.cargar_mayor(M, alcance=A)
        informe = p.informe()
        self.verificar_control(informe, 12, "278.00", "1815.00", "-1537.00",
                               [(9, "548.00"), (2, "-200.00"), (1, "-70.00")])
        self.assertEqual(informe.modalidades, ("M2",))
        self.assertFalse(informe.cierres)
        self.assertEqual(informe.controles()["observaciones_contables"], 6)
        self.assertEqual(informe.controles()["vinculos_contables_verificados"], 2)
        self.assertTrue(any("AS-999" in i.motivo for i in informe.incidencias))
        for original, m, categoria in zip(leer_csv(B)[1], informe.movimientos, informe.clasificaciones):
            self.assertEqual(original, m.original.observacion.registro_original)
            self.assertEqual(m.original.importe, Decimal(original["Importe"]))
            self.assertEqual((categoria.categoria_sugerida_id, categoria.confianza, categoria.regla_id),
                             ORACULO_M2[original["IdBanco"]])
        evidencia = self.clasificacion(informe, "BN-001")[1].evidencias[0]
        self.assertEqual((evidencia.fuente, evidencia.senal), ("mayor", "CXC-SIM"))
        self.assertTrue(evidencia.vinculo_id)
        solo_mayor = self.piloto()
        solo_mayor.cargar_mayor(M, alcance=A)
        self.assertFalse(solo_mayor.informe().movimientos)

    def test_t04_extracto_solo(self):
        informe = self.m3().informe()
        self.verificar_control(informe, 12, "278.00", "1815.00", "-1537.00",
                               [(9, "-522.00"), (3, "800.00"), (0, "0.00")])
        self.assertEqual(informe.modalidades, ("M3",))
        self.assertEqual(informe.lotes[0].contenido, B)
        self.assertEqual(
            [(m.original.id_banco, c.categoria_sugerida_id, c.confianza, c.regla_id)
             for m, c in zip(informe.movimientos, informe.clasificaciones)], list(ORACULO_M3))
        sin_datos = self.m3(extracto("BN-001", Descripcion="", Referencia="")).informe()
        self.assertEqual(sin_datos.clasificaciones[0].confianza, "sin_evidencia")
        self.assertEqual(sin_datos.clasificaciones[0].resultado_evaluacion, "sin_clasificar")
        self.assertEqual(sin_datos.controles()["total_firmado"], Decimal("1000.00"))

    def test_t05_enriquecimiento_idempotente(self):
        p = self.m3()
        antes = p.informe()
        movimiento, _ = self.clasificacion(antes, "BN-001")
        p.cargar_mayor(M, alcance=A)
        despues = p.informe()
        self.assertEqual(despues.modalidades, ("M2",))
        self.assertEqual(self.clasificacion(despues, "BN-001")[0], movimiento)
        self.assertEqual(self.clasificacion(despues, "BN-001")[1].categoria_sugerida_id, "ENT.OPE.COB.CLI")
        self.assertEqual(despues.controles()["vinculos_contables_verificados"], 2)
        self.assertEqual(despues.controles()["movimientos_resueltos"], 12)
        p.cargar_mayor(M, alcance=A, nombre="mismo-mayor.csv")
        self.assertEqual(despues.a_json(), p.informe().a_json())

    def test_t06_recarga_y_mapeo(self):
        p = self.m3()
        antes = p.informe()
        p.cargar_extracto(B, alcance=A, nombre="otra-copia.csv")
        self.assertEqual(antes.a_json(), p.informe().a_json())
        columnas = tuple((k, {"referencia_original": "Descripcion", "descripcion_original": "Referencia"}.get(k, v))
                         for k, v in EXTRACTO_V01.mapeo)
        p.cargar_extracto(B, alcance=A, perfil=replace(EXTRACTO_V01, mapeo=columnas))
        despues = p.informe()
        self.assertEqual(despues.controles()["observaciones_bancarias"], 12)
        self.assertEqual(despues.controles()["movimientos_resueltos"], 12)
        self.assertEqual(despues.incidencias[-1].codigo, "mapeo_en_conflicto")

    def test_t07_misma_identidad_entre_modalidades(self):
        p = self.piloto()
        antes = self.cierre(p)
        fila = extracto("BN-001")
        obs = preparar_extracto(fila, A).observaciones[0]
        m, _ = self.clasificacion(antes, "B-00001")
        correspondencia = Correspondencia(A, m.observaciones_ids[0], obs.observacion_id)
        p.cargar_extracto(fila, alcance=A, correspondencias=(correspondencia,))
        despues = p.informe()
        nuevo, _ = self.clasificacion(despues, "B-00001")
        self.assertEqual((nuevo.movimiento_id, nuevo.original), (m.movimiento_id, m.original))
        self.assertEqual(nuevo.observaciones_ids, m.observaciones_ids + (obs.observacion_id,))
        self.assertEqual(nuevo.identificadores_banco, (("BANCO-SIM", "BN-001"),))
        self.assertEqual(despues.controles()["movimientos_resueltos"], 4)
        self.assertEqual(despues.controles()["total_firmado"], Decimal("785.00"))

    def test_t08_coincidencia_sin_enlace(self):
        p = self.piloto()
        self.cierre(p)
        p.cargar_extracto(extracto("BN-001"), alcance=A)
        informe = p.informe()
        control = informe.controles()
        self.assertEqual(control["movimientos_resueltos"], 4)
        self.assertEqual(control["total_firmado"], Decimal("785.00"))
        self.assertEqual(control["observaciones_en_revision"], 1)
        self.assertEqual(control["importe_en_revision"], Decimal("1000.00"))
        self.assertEqual(informe.revisiones_identidad[0].fila.id_banco, "BN-001")
        self.assertEqual(informe.revisiones_identidad[0].motivo.codigo, "identidad_ambigua")
        self.assertEqual(len(informe.revisiones_identidad[0].candidatos), 1)

    def test_t09_pagos_iguales_legitimos(self):
        for cambios in ({}, {"IdBanco": ""}):
            with self.subTest(cambios=cambios):
                resultado = self.m3(extracto("BN-006", "BN-007", **cambios)).informe()
                self.assertEqual(len({m.movimiento_id for m in resultado.movimientos}), 2)
                self.assertEqual(resultado.controles()["total_firmado"], Decimal("-200.00"))
                self.assertFalse(resultado.revisiones_identidad)

    def test_t10_solape_con_id_confiable(self):
        p = self.m3()
        encabezado, filas = leer_csv(extracto("BN-006"))
        p.cargar_extracto(crear_csv(encabezado, filas + [dict(filas[0], IdBanco="BN-013")]), alcance=A)
        informe = p.informe()
        self.assertEqual(len(self.clasificacion(informe, "BN-006")[0].observaciones_ids), 2)
        control = informe.controles()
        self.assertEqual((control["movimientos_resueltos"], control["observaciones_bancarias"]), (13, 14))
        self.assertEqual(control["total_firmado"], Decimal("178.00"))
        self.assertFalse(informe.revisiones_identidad)

    def test_t11_id_repetido_o_discrepante(self):
        p = self.m3()
        p.cargar_extracto(extracto("BN-006", Importe="-101.00"), alcance=A)
        informe = p.informe()
        self.assertEqual(len(informe.movimientos), 12)
        self.assertEqual(self.clasificacion(informe, "BN-006")[0].original.importe, Decimal("-100.00"))
        self.assertEqual(informe.revisiones_identidad[0].motivo.codigo, "identidad_contradictoria")
        self.assertEqual(informe.controles()["importe_en_revision"], Decimal("-101.00"))
        repetidos = self.m3(extracto("BN-006", "BN-007", IdBanco="BN-006")).informe()
        self.assertFalse(repetidos.movimientos)
        self.assertEqual(len(repetidos.revisiones_identidad), 2)
        self.assertEqual({r.motivo.codigo for r in repetidos.revisiones_identidad}, {"id_banco_repetido"})

    def test_t12_candidatos_multiples(self):
        p = self.m3()
        p.cargar_extracto(extracto("BN-006", IdBanco=""), alcance=A)
        informe = p.informe()
        self.assertEqual(len(informe.movimientos), 12)
        self.assertEqual(informe.controles()["total_firmado"], Decimal("278.00"))
        self.assertEqual(informe.controles()["importe_en_revision"], Decimal("-100.00"))
        r = informe.revisiones_identidad[0]
        self.assertEqual(set(r.candidatos), {self.clasificacion(informe, id_)[0].movimiento_id for id_ in ("BN-006", "BN-007")})
        self.assertEqual(len(r.motivo.localizadores), 3)

    def test_t13_traspaso_propio(self):
        positivo = self.m3(extracto("BN-005")).informe()
        c = positivo.clasificaciones[0]
        self.assertEqual((c.categoria_sugerida_id, c.confianza), ("SAL.INT.TRA.ENV", "alta"))
        self.assertEqual(len(positivo.movimientos), 1)
        self.assertIn("TRP-05", c.evidencias[0].senal)
        sin_maestro = self.m3(extracto("BN-005"), cuentas_propias={}).informe()
        sin_comprobante = self.m3(extracto("BN-005", Comprobante="")).informe()
        for informe in (sin_maestro, sin_comprobante):
            self.assertEqual(informe.clasificaciones[0].resultado_evaluacion, "sin_clasificar")

    def test_t14_comisiones_impuestos_nomina(self):
        informe = self.m3().informe()
        for id_, categoria, confianza, regla in ORACULO_M3:
            if id_ in {"BN-002", "BN-003", "BN-004", "BN-012"}:
                c = self.clasificacion(informe, id_)[1]
                self.assertEqual((c.categoria_sugerida_id, c.confianza, c.regla_id), (categoria, confianza, regla))
                self.assertEqual(c.evidencias[0].fuente, "extracto")
                self.assertTrue(c.evidencias[0].observacion_id)
                self.assertTrue(c.evidencias[0].explicacion)
        generica = self.m3(extracto("BN-002", Descripcion="comisión")).informe()
        self.assertIsNone(generica.clasificaciones[0].categoria_sugerida_id)
        tarifa = self.m3(extracto("BN-002", Descripcion="comisión transferencia")).informe()
        self.assertEqual(tarifa.clasificaciones[0].categoria_sugerida_id, "SAL.OPE.GSB.COM")

    def test_t15_categorias_contradictorias(self):
        for homologada in ("IVA-SIM", ""):
            with self.subTest(homologada=homologada):
                p = self.m3()
                p.cargar_mayor(modificar_mayor(lambda f: f.update(CuentaContable=homologada)
                                              if f["Asiento"] == "AS-008" and f["Rol"] == "contrapartida" else None), alcance=A)
                c = self.clasificacion(p.informe(), "BN-008")[1]
                if homologada:
                    self.assertEqual(c.resultado_evaluacion, "requiere_revision")
                    self.assertIsNone(c.categoria_sugerida_id)
                    self.assertEqual({e.regla_id for e in c.evidencias}, {"R-NOM", "R-CTB"})
                    self.assertEqual({e.fuente for e in c.evidencias}, {"extracto", "mayor"})
                else:
                    self.assertEqual(c.categoria_sugerida_id, "SAL.OPE.PER.NOM")

    def test_t16_campos_en_conflicto(self):
        for campo, valor in (("Importe", "999.99"), ("Moneda", "USD")):
            with self.subTest(campo=campo):
                p = self.m3()
                p.cargar_mayor(modificar_mayor(lambda f: f.update({campo: valor})
                                              if (f["Asiento"], f["Linea"]) == ("AS-001", "01") else None), alcance=A)
                informe = p.informe()
                m, c = self.clasificacion(informe, "BN-001")
                self.assertEqual(m.original.importe, Decimal("1000.00"))
                self.assertEqual(c.resultado_evaluacion, "requiere_revision")
                self.assertIsNone(c.categoria_sugerida_id)
                self.assertTrue(any(valor in a.motivo and "0007" in a.motivo for a in c.incidencias))
                self.assertEqual({e.fuente for e in c.evidencias}, {"extracto", "mayor"})
                self.assertEqual(len(informe.movimientos), 12)
        signo_opuesto = self.m3(extracto("BN-004", Importe="500.00")).informe().clasificaciones[0]
        self.assertEqual(signo_opuesto.resultado_evaluacion, "requiere_revision")
        self.assertEqual(signo_opuesto.incidencias[0].codigo, "signo_incompatible")

    def test_t17_categoria_confirmada(self):
        p = self.m3()
        m, _ = self.clasificacion(p.informe(), "BN-008")
        fixture_confirmado = {m.movimiento_id: "SAL.OPE.PER.NOM"}
        p.cargar_mayor(M, alcance=A)
        c = self.clasificacion(p.informe(confirmadas=fixture_confirmado), "BN-008")[1]
        self.assertEqual(c.categoria_confirmada_id, "SAL.OPE.PER.NOM")
        self.assertEqual(c.estado_confirmacion, "confirmada")
        self.assertEqual(c.resultado_evaluacion, "requiere_revision")
        self.assertIsNone(c.categoria_sugerida_id)
        self.assertEqual(fixture_confirmado, {m.movimiento_id: "SAL.OPE.PER.NOM"})
        self.assertIsNone(self.clasificacion(p.informe(), "BN-008")[1].categoria_confirmada_id)

    def test_t18_reverso_sin_original(self):
        con_original = self.m3(extracto("BN-002", "BN-009")).informe()
        c = self.clasificacion(con_original, "BN-009")[1]
        self.assertEqual((c.regla_id, c.confianza), ("R-REV", "alta"))
        self.assertEqual(len(con_original.movimientos), 2)
        self.assertEqual(con_original.vinculos[0].cardinalidad, (2, 0))
        self.assertTrue(c.evidencias[0].vinculo_id)
        sin_original = self.m3(extracto("BN-009")).informe()
        self.assertEqual(sin_original.clasificaciones[0].resultado_evaluacion, "requiere_revision")
        self.assertEqual(sin_original.controles()["total_firmado"], Decimal("15.00"))

    def test_t19_anulacion_y_grupos(self):
        p = self.m3(extracto("BN-001"))
        p.cargar_mayor(modificar_mayor(lambda f: f.update(Anulado="si")
                                      if f["Asiento"] == "AS-001" and f["Linea"] == "01" else None), alcance=A)
        informe = p.informe()
        self.assertEqual(len(informe.movimientos), 1)
        self.assertEqual(informe.controles()["vinculos_contables_verificados"], 0)
        self.assertIsNone(informe.clasificaciones[0].categoria_sugerida_id)
        encabezado, filas = leer_csv(M)
        contable = filas[:2]
        contable[0]["Importe"] = "600.00"
        contable.append(dict(contable[0], Linea="03", Importe="400.00"))
        p = self.m3(extracto("BN-001"))
        p.cargar_mayor(crear_csv(encabezado, contable), alcance=A)
        informe = p.informe()
        mov_id = informe.movimientos[0].movimiento_id
        ids = tuple(e.evidencia_contable_id for e in informe.evidencias_contables)
        con_grupo = p.informe(grupos=(GrupoExplicito((mov_id,), ids),))
        self.assertIsNone(con_grupo.clasificaciones[0].categoria_sugerida_id)
        self.assertEqual(con_grupo.vinculos[0].cardinalidad, (1, 3))
        self.assertEqual(con_grupo.vinculos[0].estado, "verificado")
        atribuido = p.informe(grupos=(GrupoExplicito((mov_id,), ids, ((mov_id, ids[1]),)),))
        self.assertEqual(atribuido.controles()["total_firmado"], Decimal("1000.00"))
        self.assertEqual(atribuido.clasificaciones[0].categoria_sugerida_id, "ENT.OPE.COB.CLI")
        sin_atribucion = GrupoExplicito((mov_id,), ids)
        con_atribucion = GrupoExplicito((mov_id,), ids, ((mov_id, ids[1]),))
        self.assertEqual(p.informe(grupos=(con_atribucion, con_atribucion)).a_json(), atribuido.a_json())
        ambiguo = p.informe(grupos=(sin_atribucion, con_atribucion))
        self.assertEqual(ambiguo.clasificaciones[0].resultado_evaluacion, "requiere_revision")
        self.assertEqual(ambiguo.clasificaciones[0].incidencias[0].codigo, "grupo_superpuesto")

    def test_t20_entradas_de_distinta_calidad(self):
        encabezado, filas = leer_csv(extracto("BN-001"))
        variantes = [
            {"Importe": "0.00"}, {"Importe": "1.001"}, {"Moneda": "USD"},
            {"Fecha": "2026-02-30"}, {"Descripcion": "Saldo inicial", "Importe": "1234.00"},
        ]
        registro = filas[0]
        filas.extend(dict(registro, IdBanco=f"ERROR-{n}", **datos) for n, datos in enumerate(variantes, 1))
        informe = self.m3(crear_csv(encabezado, filas)).informe()
        self.assertEqual(len(informe.movimientos), 1)
        self.assertEqual(len(informe.observaciones), 6)
        self.assertEqual(informe.movimientos[0].original.referencia_original, "0007")
        self.assertEqual({i.codigo for i in informe.incidencias}, {
            "omitida_cero", "precision_invalida", "moneda_incompatible", "fecha_invalida", "omitida_saldo",
        })
        self.assertEqual(next(i.moneda for i in informe.incidencias if i.codigo == "moneda_incompatible"), "USD")
        p = self.piloto()
        p.cargar_extracto(b"Fecha,Moneda,Importe\n\"rotura", alcance=A)
        self.assertEqual(p.informe().lotes[0].estado, "rechazado")
        self.assertEqual(p.informe().incidencias[0].codigo, "csv_invalido")
        self.assertFalse(p.informe().movimientos)

    def test_t21_alcance(self):
        p = self.piloto()
        for distinto in (Alcance("PERSONA-SIM-B", A.cuenta_id), replace(A, cuenta_id="CTA-SIM-02")):
            self.cierre(p, alcance=distinto)
            p.cargar_mayor(M, alcance=distinto)
            p.cargar_extracto(B, alcance=distinto)
        informe = p.informe()
        self.assertFalse(informe.movimientos or informe.observaciones or informe.lotes or informe.cierres or informe.evidencias_contables)
        self.assertEqual({a.codigo for a in informe.incidencias}, {"alcance_incompatible"})
        self.assertNotIn("PERSONA-SIM-B", informe.a_json())

    def test_t22_reproduccion_sin_red_ni_escrituras(self):
        def bloquear(*_args, **_kwargs):
            self.fail("El piloto intentó abrir un archivo o usar red.")

        def ejecutar():
            p = self.m3()
            p.cargar_mayor(M, alcance=A)
            return p.informe().a_json()

        with patch("builtins.open", side_effect=bloquear), patch("io.open", side_effect=bloquear), patch.object(socket, "socket", side_effect=bloquear):
            primero, segundo = ejecutar(), ejecutar()
        self.assertEqual(primero, segundo)
        resultado = json.loads(primero)
        self.assertEqual(resultado["version"], "0.1")
        self.assertEqual(resultado["controles"]["total_firmado"], "278.00")
        self.assertEqual(resultado["movimientos"][0]["clasificacion"]["estado_confirmacion"], "sin_confirmacion")
        self.assertNotIn("contenido", resultado["lotes"][0])
        self.assertIn("ENT.OPE.COB.CLI", CATALOGO)

    def test_t23_historico_actualizado(self):
        p = self.piloto()
        antes = self.cierre(p)
        modificado = deepcopy(C)
        modificado["etiqueta"] = "Etiqueta de prueba actualizada"
        modificado["consolidado_rows"][0]["Marca Conciliación"] = "Por conciliar (Banco)"
        editado = self.cierre(p, modificado)
        self.assertEqual(antes.movimientos, editado.movimientos)
        self.assertEqual(antes.observaciones, editado.observaciones)
        self.assertEqual(len(editado.lotes), 1)
        self.assertEqual(editado.cierres[0].datos["etiqueta"], modificado["etiqueta"])
        modificado["movs_banco_raw"][0]["descripcion"] = "Texto fuente diferente"
        snapshot = self.cierre(p, modificado)
        self.assertEqual(len(snapshot.lotes), 2)
        self.assertEqual(len(snapshot.movimientos), 4)
        self.assertEqual(len(snapshot.revisiones_identidad), 4)

    def test_t24_estados_independientes(self):
        p = self.piloto()
        perfil = replace(PERFIL_CIERRE, estados_banco=((1, "conciliado"), (2, "pendiente")))
        informe = self.cierre(p, perfil=perfil)
        m1, c1 = self.clasificacion(informe, "B-00001")
        m2, c2 = self.clasificacion(informe, "B-00002")
        self.assertEqual(m1.original.estado_conciliacion, "conciliado")
        self.assertEqual(c1.resultado_evaluacion, "sin_clasificar")
        self.assertEqual(m2.original.estado_conciliacion, "pendiente")
        self.assertEqual(c2.categoria_sugerida_id, "SAL.OPE.GSB.COM")
        nueva = p.informe(confirmadas={m2.movimiento_id: "SAL.FIN.GFI.COM"})
        self.assertEqual(self.clasificacion(nueva, "B-00002")[0].original.estado_conciliacion, "pendiente")
        self.assertEqual(self.clasificacion(nueva, "B-00002")[1].resultado_evaluacion, "requiere_revision")


if __name__ == "__main__":
    unittest.main()
