"""Pruebas optativas en un PostgreSQL nuevo, limitado a 127.0.0.1."""
import json
import os
from pathlib import Path
from secrets import token_hex
import socket
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from psycopg import sql
from psycopg.errors import ReadOnlySqlTransaction
from streamlit.testing.v1 import AppTest

import seguridad
from test_estabilizacion import APP, CLAVE_FICTICIA
from test_historial_bi import C
from vista_historial_bi import CuentaPiloto, _analizar, _listar


_BINARIOS = os.environ.get("TESORIQ_PRUEBA_PG_BIN")


@unittest.skipUnless(_BINARIOS and os.name == "posix", "Requiere TESORIQ_PRUEBA_PG_BIN en un sistema Unix.")
class BI05BPostgreSQLTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directorio = Path(cls.enterClassContext(TemporaryDirectory(prefix="tesoriq-bi05b-")))
        datos = directorio / "db"
        binarios = Path(_BINARIOS)
        with socket.socket() as reserva:
            reserva.bind(("127.0.0.1", 0))
            puerto = reserva.getsockname()[1]
        clave_admin = token_hex(24)
        archivo_clave = directorio / "init.pw"
        archivo_clave.write_text(clave_admin + "\n", encoding="utf-8")
        subprocess.run(
            [binarios / "initdb", "-D", datos, "-U", "postgres", "--auth=scram-sha-256", "--locale=C",
             "--encoding=UTF8", f"--pwfile={archivo_clave}"],
            check=True, capture_output=True, timeout=45,
        )
        archivo_clave.unlink()
        control = [binarios / "pg_ctl", "-D", datos, "-t", "12"]
        opciones = f"-c listen_addresses=127.0.0.1 -c unix_socket_directories='' -p {puerto}"
        subprocess.run(
            [*control, "-l", directorio / "postgres.log", "-o", opciones, "-w", "start"],
            check=True, capture_output=True, timeout=20,
        )
        cls.addClassCleanup(subprocess.run, [*control, "-m", "fast", "-w", "stop"],
                            check=True, capture_output=True, timeout=20)

        base = f"host=127.0.0.1 hostaddr=127.0.0.1 port={puerto} dbname=postgres"
        clave_app = token_hex(24)
        cls.dsn = f"{base} user=tesoriq_app_prueba password={clave_app}"
        cls.dsn_admin = f"{base} user=postgres password={clave_admin}"
        with seguridad.conectar(cls.dsn_admin) as conn:
            esquema = APP.parent / "migraciones" / "001_persistencia.sql"
            conn.execute(esquema.read_text(encoding="utf-8"))
            conn.execute(sql.SQL("CREATE ROLE tesoriq_app_prueba LOGIN PASSWORD {}").format(sql.Literal(clave_app)))
            conn.execute("GRANT USAGE ON SCHEMA tesoriq TO tesoriq_app_prueba")
            conn.execute("GRANT SELECT ON tesoriq.usuarios, tesoriq.historial TO tesoriq_app_prueba")
            conn.execute("GRANT UPDATE ON tesoriq.historial TO tesoriq_app_prueba")
            for nombre, rol in (("persona_a", "usuario"), ("persona_b", "usuario"), ("admin_bi", "admin")):
                seguridad.crear_usuario(conn, nombre, nombre, CLAVE_FICTICIA, rol)
            cls.ids = {u["username"]: u["id"] for u in seguridad.listar_usuarios(conn)}
            seguridad.guardar_historial(conn, cls.ids["persona_a"], dict(C, id_cierre="cierre_a"))
            seguridad.guardar_historial(conn, cls.ids["persona_b"], dict(C, id_cierre="cierre_b"))
        cls.configuracion = json.dumps({
            str(usuario): {"cuenta": "CTA-SIM", "cierres": ["cierre_a", "cierre_b"]} for usuario in cls.ids.values()
        })

    def test_permisos_y_transaccion_real_de_lectura(self):
        cuenta = CuentaPiloto("CTA-SIM", frozenset({"cierre_a", "cierre_b"}))
        for nombre, esperado in (("persona_a", ["cierre_a"]), ("persona_b", ["cierre_b"]), ("admin_bi", [])):
            with self.subTest(nombre=nombre):
                sesion = {"autenticado": True, "usuario_id": self.ids[nombre]}
                with seguridad.conectar(self.dsn) as conn:
                    self.assertEqual([fila["id_cierre"] for fila in _listar(conn, sesion)], esperado)
                    self.assertEqual(conn.execute("SHOW transaction_read_only").fetchone()["transaction_read_only"], "on")
                with seguridad.conectar(self.dsn) as conn:
                    informe = _analizar(conn, sesion, "cierre_b", cuenta).informe
                    self.assertEqual(informe is not None, nombre == "persona_b")

        with self.assertRaises(ReadOnlySqlTransaction), seguridad.conectar(self.dsn) as conn:
            _listar(conn, {"autenticado": True, "usuario_id": self.ids["persona_a"]})
            conn.execute("UPDATE tesoriq.historial SET payload = payload WHERE FALSE")

    def test_aplicacion_con_postgresql_conserva_historial_y_revoca_sesion(self):
        def payloads():
            with seguridad.conectar(self.dsn) as conn:
                return conn.execute("SELECT id, payload FROM tesoriq.historial ORDER BY id").fetchall()

        def estado(activo):
            with seguridad.conectar(self.dsn_admin) as conn:
                seguridad.cambiar_estado_usuario(conn, self.ids["persona_a"], activo, self.ids["admin_bi"])

        antes = payloads()
        self.addCleanup(estado, True)
        with patch.dict(os.environ, {"TESORIQ_DATABASE_URL": self.dsn, "TESORIQ_BI_HISTORIAL": self.configuracion}):
            app = AppTest.from_file(str(APP)).run()
            app.text_input[0].set_value("persona_a")
            app.text_input[1].set_value(CLAVE_FICTICIA)
            next(b for b in app.button if b.label == "Ingresar a TESORIQ").click().run()
            next(b for b in app.sidebar.button if b.label == "Inteligencia bancaria").click().run()
            selector = app.selectbox(key="bi_cierre_historico")
            self.assertEqual([opcion.split(" · ")[-1] for opcion in selector.options], ["cierre_a"])
            selector.set_value("cierre_a").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe[0].value), 4)
            self.assertIn("785,00", "\n".join(e.proto.body for e in app.get("html")))
            estado(False)
            app.run()
            self.assertEqual(app.text_input[0].label, "Usuario")
            self.assertFalse(app.dataframe)
        self.assertEqual(payloads(), antes)
