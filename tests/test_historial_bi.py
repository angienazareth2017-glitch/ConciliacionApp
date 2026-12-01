"""Cierres y cuentas sintéticos en SQLite en memoria, sin db desplegada."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import Mock

from historial_bi import analizar_cierres_propios, leer_cierre_propio, listar_cierres_propios


C = json.loads((Path(__file__).parent / "fixtures" / "bi_v01" / "cierre.json").read_text(encoding="utf-8"))
A = {"autenticado": True, "usuario_id": 101, "rol_usuario": "usuario"}
B = {"autenticado": True, "usuario_id": 202, "rol_usuario": "usuario"}
ADMIN = {"autenticado": True, "usuario_id": 303, "rol_usuario": "admin"}
CUENTA = "CTA-SIM-01"


class SQLiteLectura:
    """Traduce los parámetros de Psycopg y ejecuta las consultas reales de la capa."""
    def __init__(self, db):
        self.db = db
        self.llamadas = []

    def execute(self, sql, parametros):
        self.llamadas.append((sql, parametros))
        return self.db.execute(sql.replace("%s", "?"), parametros)


class HistorialBITest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            ATTACH DATABASE ':memory:' AS tesoriq;
            CREATE TABLE tesoriq.usuarios (id INTEGER PRIMARY KEY, activo BOOLEAN NOT NULL);
            CREATE TABLE tesoriq.historial (
                id INTEGER PRIMARY KEY, usuario_id INTEGER NOT NULL, id_cierre TEXT NOT NULL,
                payload TEXT NOT NULL, creado_en TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (usuario_id, id_cierre)
            );
            INSERT INTO tesoriq.usuarios VALUES (101, 1), (202, 1), (303, 1), (404, 0);
        """)
        self.registrar(101, "propio", C)
        self.registrar(202, "ajeno", dict(C, etiqueta="Cierre sintético de B"))
        self.registrar(404, "inactivo", C)
        self.conn = SQLiteLectura(self.db)

    def registrar(self, usuario, cierre, payload):
        contenido = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
        self.db.execute("INSERT INTO tesoriq.historial (usuario_id, id_cierre, payload) VALUES (?, ?, ?)",
                        (usuario, cierre, contenido))

    def analizar(self, *ids, sesion=A, asignaciones=None, cuenta=CUENTA):
        if asignaciones is None:
            asignaciones = {id_: cuenta for id_ in ids if isinstance(id_, str)}
        return analizar_cierres_propios(self.conn, sesion_servidor=sesion, ids_cierre=ids,
                                        cuenta_id=cuenta, cuentas_por_cierre=asignaciones)

    def test_consultas_exigen_sesion_autenticada_y_usuario_valido(self):
        sin_sql = Mock()
        for sesion in ({}, {"usuario_id": 101}, {"autenticado": 1, "usuario_id": 101},
                       {"autenticado": True, "usuario_id": True}, {"autenticado": True, "usuario_id": "101"},
                       {"autenticado": True, "usuario_id": 2**63}):
            with self.subTest(sesion=sesion):
                self.assertEqual(listar_cierres_propios(sin_sql, sesion_servidor=sesion), ())
                self.assertIsNone(leer_cierre_propio(sin_sql, sesion_servidor=sesion, id_cierre="propio"))
                resultado = self.analizar("propio", sesion=sesion)
                self.assertIsNone(resultado.informe)
                self.assertEqual(resultado.incidencias[0].codigo, "sesion_requerida")
        sin_sql.execute.assert_not_called()
        self.assertFalse(self.conn.llamadas)

    def test_propietario_lista_y_lee_incluso_con_ids_repetidos_entre_personas(self):
        self.registrar(202, "propio", dict(C, etiqueta="Otro cierre sintético"))
        for sesion, usuario, etiqueta in ((A, 101, C["etiqueta"]), (B, 202, "Otro cierre sintético")):
            with self.subTest(usuario=usuario):
                cierre = leer_cierre_propio(self.conn, sesion_servidor=sesion, id_cierre="propio")
                self.assertEqual(cierre.usuario_id, usuario)
                self.assertEqual(json.loads(cierre.payload)["etiqueta"], etiqueta)
        filas = listar_cierres_propios(self.conn, sesion_servidor=A)
        self.assertEqual([fila["id_cierre"] for fila in filas], ["propio"])
        self.assertEqual(set(filas[0]), {"id_cierre", "creado_en"})

    def test_cierre_ajeno_y_ausente_tienen_misma_respuesta_sin_excepcion_admin(self):
        for sesion in (A, ADMIN):
            with self.subTest(sesion=sesion):
                fallo = self.analizar("ajeno", sesion=sesion)
                self.assertEqual(fallo, self.analizar("inexistente", sesion=sesion))
                self.assertIsNone(fallo.informe)
                self.assertEqual(fallo.incidencias[0].codigo, "cierre_no_disponible")
                self.assertFalse(fallo.incidencias[0].localizadores)
        self.assertEqual(listar_cierres_propios(self.conn, sesion_servidor=ADMIN), ())

    def test_id_manipulado_es_dato_y_ninguna_parte_redefine_propietario(self):
        ids_validos = ("propio/ajeno", "propio'202", "propio ", "202:ajeno")
        for id_ in ids_validos:
            with self.subTest(id=id_):
                self.assertIsNone(leer_cierre_propio(self.conn, sesion_servidor=A, id_cierre=id_))
                sql, parametros = self.conn.llamadas[-1]
                self.assertEqual(parametros, (101, id_))
                self.assertNotIn(id_, sql)
        n = len(self.conn.llamadas)
        for id_ in (None, "", " ", dict(id="ajeno"), 202, "propio\x00"):
            self.assertIsNone(leer_cierre_propio(self.conn, sesion_servidor=A, id_cierre=id_))
        self.assertEqual(len(self.conn.llamadas), n)

    def test_inactivo_y_revocacion_aplican_en_cada_lectura(self):
        self.assertIsNone(leer_cierre_propio(self.conn, sesion_servidor={"autenticado": True, "usuario_id": 404},
                                            id_cierre="inactivo"))
        self.assertIsNotNone(leer_cierre_propio(self.conn, sesion_servidor=A, id_cierre="propio"))
        self.db.execute("UPDATE tesoriq.usuarios SET activo = 0 WHERE id = 101")
        self.assertIsNone(leer_cierre_propio(self.conn, sesion_servidor=A, id_cierre="propio"))
        self.assertEqual(listar_cierres_propios(self.conn, sesion_servidor=A), ())

    def test_conserva_originales_y_controles_con_conexion_de_solo_lectura(self):
        original = leer_cierre_propio(self.conn, sesion_servidor=A, id_cierre="propio").payload
        self.db.execute("PRAGMA query_only = ON")
        informe = self.analizar("propio", "propio").informe
        controles = informe.controles()
        self.assertEqual((controles["movimientos_resueltos"], controles["total_firmado"]), (4, Decimal("785.00")))
        self.assertEqual(controles["entradas"], Decimal("1000.00"))
        self.assertEqual(controles["salidas"], Decimal("-215.00"))
        self.assertEqual(controles["vinculos_contables_verificados"], 0)
        self.assertEqual(len(informe.lotes), 1)
        self.assertEqual([m.original.observacion.registro_original for m in informe.movimientos], C["movs_banco_raw"])
        self.assertTrue(all(m.original.estado_conciliacion == "desconocido" for m in informe.movimientos))
        self.assertTrue(all(c.categoria_confirmada_id is None for c in informe.clasificaciones))
        self.assertEqual(leer_cierre_propio(self.conn, sesion_servidor=A, id_cierre="propio").payload, original)
        self.assertTrue(all(sql.lstrip().startswith("SELECT") for sql, _ in self.conn.llamadas))

    def test_payload_y_cierre_no_atribuido_no_definen_cuenta_ni_sesion(self):
        archivo = dict(C, cuenta_id=CUENTA, usuario_id=202, id_cierre="ajeno")
        self.registrar(101, "con-metadatos", archivo)
        vacio = self.analizar("con-metadatos", asignaciones={})
        self.assertIsNone(vacio.informe)
        self.assertEqual(vacio.incidencias[0].codigo, "cuenta_no_atribuida")
        otro = self.analizar("con-metadatos", asignaciones={"con-metadatos": "CTA-SIM-02"})
        self.assertIsNone(otro.informe)
        informe = self.analizar("con-metadatos").informe
        self.assertEqual(informe.alcance.propietario_id, "101")
        self.assertEqual(informe.cierres[0].id_cierre, "con-metadatos")
        self.assertEqual(informe.alcance.cuenta_id, CUENTA)

    def test_solo_mayor_y_consolidado_sin_detalle_no_producen_efectivo(self):
        archivo = deepcopy(C)
        del archivo["movs_banco_raw"]
        self.registrar(101, "solo-mayor", archivo)
        informe = self.analizar("solo-mayor").informe
        self.assertFalse(informe.movimientos)
        self.assertEqual(informe.cierres[0].estado, "sin_detalle")
        self.assertTrue(informe.evidencias_contables)
        self.assertEqual(informe.controles()["total_firmado"], Decimal("0.00"))

    def test_incompletos_no_reciben_fecha_monto_moneda_o_referencia_inventados(self):
        archivo = deepcopy(C)
        original = archivo["movs_banco_raw"][0]
        del original["referencia"]
        incompletas = []
        for n, campo in enumerate(("fecha", "monto", "moneda"), 1):
            fila = dict(original, id=f"FALTA-{n}")
            del fila[campo]
            incompletas.append(fila)
        archivo["movs_banco_raw"] = [original] + incompletas
        self.registrar(101, "incompleto", archivo)
        informe = self.analizar("incompleto").informe
        self.assertEqual(len(informe.movimientos), 1)
        aceptado = informe.movimientos[0].original
        self.assertIsNone(aceptado.referencia_original)
        self.assertIn("referencia", aceptado.observacion.campos_faltantes)
        self.assertEqual({i.codigo for i in informe.incidencias},
                         {"fecha_invalida", "importe_invalido", "moneda_invalida"})
        self.assertEqual(informe.controles()["total_firmado"], Decimal("1000.00"))

    def test_nan_editorial_no_influye_y_nan_en_el_importe_se_rechaza(self):
        archivo = deepcopy(C)
        archivo["consolidado_rows"][0]["Banco - Monto"] = float("nan")
        archivo["analisis_ia"] = "Marcador de ejemplo fuera de BI"
        archivo["movs_banco_raw"][1]["monto"] = float("nan")
        self.registrar(101, "nan", archivo)
        informe = self.analizar("nan").informe
        self.assertEqual(informe.controles()["total_firmado"], Decimal("800.00"))
        obs = next(o for o in informe.observaciones if o.id_legado == "B-00002")
        self.assertIn("valor_no_finito", obs.registro_original["monto"])
        self.assertIn("importe_invalido", {i.codigo for i in informe.incidencias})
        self.assertNotIn("Marcador de ejemplo", informe.a_json())
        self.assertIn("NaN", leer_cierre_propio(self.conn, sesion_servidor=A, id_cierre="nan").payload)

    def test_json_invalido_y_claves_duplicadas_quedan_fuera_del_informe(self):
        for n, payload in enumerate(("{", "[]", '{"movs_banco_raw": [], "movs_banco_raw": []}')):
            id_ = f"invalido-{n}"
            self.registrar(101, id_, payload)
            with self.subTest(payload=payload):
                resultado = self.analizar(id_)
                self.assertIsNone(resultado.informe)
                self.assertEqual(resultado.incidencias[0].codigo, "payload_invalido")

    def test_cierres_solapados_no_duplican_importes_ni_fusionan_pagos_legitimos(self):
        archivo = deepcopy(C)
        archivo["movs_banco_raw"] = [
            C["movs_banco_raw"][0],
            dict(C["movs_banco_raw"][1], id="B-00009", fecha="2026-02-15", monto="12.00"),
        ]
        self.registrar(101, "solapado", archivo)
        informe = self.analizar("propio", "solapado", "solapado").informe
        c = informe.controles()
        self.assertEqual((c["movimientos_resueltos"], c["total_firmado"]), (5, Decimal("797.00")))
        self.assertEqual((c["observaciones_en_revision"], c["importe_en_revision"]), (1, Decimal("1000.00")))
        self.assertEqual(len([m for m in informe.movimientos if m.original.importe == Decimal("-100.00")]), 2)

    def test_id_legado_repetido_en_un_cierre_pasa_a_incidencia(self):
        archivo = deepcopy(C)
        archivo["movs_banco_raw"].append(deepcopy(archivo["movs_banco_raw"][0]))
        self.registrar(101, "repetido", archivo)
        informe = self.analizar("repetido").informe
        self.assertEqual(informe.controles()["total_firmado"], Decimal("-215.00"))
        self.assertEqual(len(informe.movimientos), 3)
        self.assertEqual(len([i for i in informe.incidencias if i.codigo == "id_legado_repetido"]), 2)
        self.assertEqual(len([o for o in informe.observaciones if o.id_legado == "B-00001"]), 2)
