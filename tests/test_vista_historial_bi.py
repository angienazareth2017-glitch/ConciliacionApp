"""Recorrido de BI-05B con sesiones normales y cierres sintéticos."""
from contextlib import contextmanager
from copy import deepcopy
import json
import os
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import seguridad
from test_estabilizacion import APP, CLAVE_FICTICIA, ConexionEnMemoria
from test_historial_bi import C


class ConexionPiloto(ConexionEnMemoria):
    def __init__(self):
        super().__init__()
        self.consultas_piloto = []

    @contextmanager
    def conectar(self, dsn):
        self.read_only = False
        with super().conectar(dsn) as conn:
            yield conn

    def execute(self, consulta, parametros=()):
        if "JOIN tesoriq.usuarios AS u" in consulta:
            self.consultas_piloto.append((self.read_only, consulta, parametros))
        return super().execute(consulta, parametros)


class VistaHistorialBITest(unittest.TestCase):
    def setUp(self):
        self.bd = ConexionPiloto()
        self.addCleanup(self.bd.db.close)
        self.enterContext(patch.object(seguridad, "conectar", self.bd.conectar))
        with self.bd.conectar(None) as conn:
            for nombre, rol in (("persona_a", "usuario"), ("persona_b", "usuario"), ("admin_bi", "admin")):
                self.assertTrue(seguridad.crear_usuario(conn, nombre, nombre, CLAVE_FICTICIA, rol)[0])
            self.ids = {u["username"]: u["id"] for u in seguridad.listar_usuarios(conn)}
            otro = deepcopy(C)
            otro["movs_banco_raw"][0]["descripcion"] = "Evidencia sintética de B"
            otro["movs_banco_raw"][0]["monto"] = "9999999999999999.13"
            for nombre, cierre, datos in (
                ("persona_a", "compartido", C),
                ("persona_a", "sin_asignar", C),
                ("persona_b", "compartido", otro),
                ("persona_b", "exclusivo_b", otro),
            ):
                seguridad.guardar_historial(conn, self.ids[nombre], dict(datos, id_cierre=cierre))
        self.configurar({
            str(self.ids["persona_a"]): {"cuenta": "CTA-SIM-A", "cierres": ["compartido", "exclusivo_b"]},
            str(self.ids["persona_b"]): {"cuenta": "CTA-SIM-B", "cierres": ["compartido", "exclusivo_b"]},
            str(self.ids["admin_bi"]): {"cuenta": "CTA-SIM-ADMIN", "cierres": ["compartido", "exclusivo_b"]},
        })

    def configurar(self, configuracion):
        self.enterContext(patch.dict(os.environ, {
            "TESORIQ_DATABASE_URL": "solo-pruebas",
            "TESORIQ_BI_HISTORIAL": json.dumps(configuracion),
        }))

    def ingresar(self, usuario, app=None):
        if app is None:
            app = AppTest.from_file(str(APP)).run()
        app.text_input[0].set_value(usuario)
        app.text_input[1].set_value(CLAVE_FICTICIA)
        next(b for b in app.button if b.label == "Ingresar a TESORIQ").click().run()
        self.assertFalse(app.exception)
        return app

    def abrir(self, app):
        next(b for b in app.sidebar.button if b.label.startswith("Inteligencia bancaria")).click().run()
        self.assertFalse(app.exception)
        return app

    @staticmethod
    def elegir(app, id_cierre="compartido"):
        return app.selectbox(key="bi_cierre_historico").set_value(id_cierre).run()

    def test_ruta_cerrada_con_configuracion_invalida_o_ausente(self):
        for valor in (None, "", "JSON roto", "{}", '{"1":{"cuenta":"???","cierres":["compartido"]}}'):
            with self.subTest(valor=valor), patch.dict(os.environ):
                if valor is None:
                    os.environ.pop("TESORIQ_BI_HISTORIAL", None)
                else:
                    os.environ["TESORIQ_BI_HISTORIAL"] = valor
                app = self.abrir(self.ingresar("persona_a"))
                self.assertTrue(any("Próximamente" in b.label for b in app.sidebar.button
                                    if b.label.startswith("Inteligencia bancaria")))
                self.assertFalse(app.selectbox)
                self.assertFalse(self.bd.consultas_piloto)

    def test_selectores_solo_ofrecen_cierres_propios_y_autorizados(self):
        app = self.abrir(self.ingresar("persona_a"))
        selector = app.selectbox(key="bi_cierre_historico")
        self.assertIsNone(selector.value)
        self.assertEqual([opcion.split(" · ")[-1] for opcion in selector.options], ["compartido"])
        self.assertEqual(len(self.bd.consultas_piloto), 1)
        self.assertFalse(app.dataframe)

    def test_parametros_de_url_no_reemplazan_propietario_ni_cierre(self):
        app = self.ingresar("persona_a")
        app.query_params["usuario_id"] = str(self.ids["persona_b"])
        app.query_params["id_cierre"] = "exclusivo_b"
        app.query_params["bi_cierre_historico"] = "exclusivo_b"
        app = self.abrir(app)
        self.assertIsNone(app.selectbox(key="bi_cierre_historico").value)
        self.assertFalse(app.dataframe)
        self.assertEqual(len(self.bd.consultas_piloto), 1)
        self.assertEqual(self.bd.consultas_piloto[0][2], (self.ids["persona_a"],))

    def test_retirar_cierre_de_configuracion_oculta_el_resultado_en_el_siguiente_paso(self):
        app = self.elegir(self.abrir(self.ingresar("persona_a")))
        self.assertTrue(app.dataframe)
        self.configurar({str(self.ids["persona_a"]): {"cuenta": "CTA-SIM-A", "cierres": ["sin_asignar"]}})
        app.run()
        self.assertFalse(app.exception)
        self.assertIsNone(app.selectbox(key="bi_cierre_historico").value)
        self.assertFalse(app.dataframe)

    def test_cierre_propio_en_lectura_con_estados_independientes_e_inmutabilidad(self):
        sql = "SELECT payload FROM tesoriq.historial ORDER BY id"
        antes = self.bd.execute(sql).fetchall()
        app = self.elegir(self.abrir(self.ingresar("persona_a")))
        self.assertFalse(app.exception)
        tabla = app.dataframe[0].value
        self.assertEqual(len(tabla), 4)
        self.assertEqual(tabla["Importe VES"].tolist(), ["1.000,00", "−15,00", "−100,00", "−100,00"])
        self.assertEqual(set(tabla["Conciliación"]), {"Desconocido"})
        self.assertEqual(set(tabla["Confirmación"]), {"Sin confirmar"})
        self.assertFalse(app.file_uploader)
        self.assertFalse(app.get("data_editor"))
        self.assertFalse(app.download_button)
        self.assertIn("785,00", "\n".join(e.proto.body for e in app.get("html")))
        self.assertEqual(self.bd.execute(sql).fetchall(), antes)
        self.assertTrue(all(lectura and consulta.strip().startswith("SELECT")
                            for lectura, consulta, _ in self.bd.consultas_piloto))

    def test_misma_clave_entre_personas_y_orden_con_decimales_exactos(self):
        app = self.elegir(self.abrir(self.ingresar("persona_b")))
        self.assertFalse(app.exception)
        orden = next(c for c in app.selectbox if c.label == "Orden de importes")
        orden.set_value("Menor a mayor").run()
        tabla = app.dataframe[0].value
        self.assertEqual(tabla["Descripción"].tolist()[-1], "Evidencia sintética de B")
        self.assertEqual(tabla["Importe VES"].tolist(), ["−100,00", "−100,00", "−15,00", "9.999.999.999.999.999,13"])

    def test_admin_con_configuracion_no_ve_cierres_ajenos(self):
        app = self.abrir(self.ingresar("admin_bi"))
        self.assertFalse(app.selectbox)
        self.assertFalse(app.dataframe)
        self.assertTrue(any("No hay cierres disponibles" in aviso.value for aviso in app.info))

    def test_revocacion_cierra_la_sesion_y_elimina_los_resultados(self):
        app = self.elegir(self.abrir(self.ingresar("persona_a")))
        self.assertTrue(app.dataframe)
        with self.bd.conectar(None) as conn:
            seguridad.cambiar_estado_usuario(conn, self.ids["persona_a"], False, self.ids["admin_bi"])
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text_input[0].label, "Usuario")
        self.assertFalse(app.dataframe)

    def test_logout_y_siguiente_cuenta_no_reutilizan_la_seleccion(self):
        app = self.elegir(self.abrir(self.ingresar("persona_a")))
        next(b for b in app.sidebar.button if b.label == "Cerrar sesión").click().run()
        self.assertFalse(app.dataframe)
        app = self.abrir(self.ingresar("persona_b", app))
        self.assertIsNone(app.selectbox(key="bi_cierre_historico").value)
        self.assertFalse(app.dataframe)
