"""Regresión local de TESORIQ con datos sintéticos y SQL en memoria."""
from contextlib import contextmanager
from io import BytesIO
import os
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch

from openpyxl import Workbook, load_workbook
import streamlit as st
from streamlit.testing.v1 import AppTest

import seguridad

APP = Path(__file__).resolve().parents[1] / "aplicacion.py"
CLAVE_FICTICIA = "SoloPruebas2026"


class ConexionEnMemoria:
    """Ejecuta las consultas de la app sin abrir una conexión a PostgreSQL."""

    def __init__(self):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.row_factory = self._fila
        self.db.create_function("translate", 3, lambda s, a, b: s.translate(str.maketrans(a, b)))
        self.db.executescript("""
            ATTACH DATABASE ':memory:' AS tesoriq;
            CREATE TABLE tesoriq.usuarios (
                id INTEGER PRIMARY KEY, username TEXT UNIQUE, nombre TEXT,
                password_hash TEXT, salt TEXT, rol TEXT, activo BOOLEAN DEFAULT TRUE,
                creado_en TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE tesoriq.historial (
                id INTEGER PRIMARY KEY, usuario_id INTEGER, id_cierre TEXT, payload TEXT,
                creado_en TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE (usuario_id, id_cierre)
            );
        """)

    @staticmethod
    def _fila(cursor, valores):
        fila = {columna[0]: valor for columna, valor in zip(cursor.description, valores)}
        if "activo" in fila:
            fila["activo"] = bool(fila["activo"])
        return fila

    def execute(self, consulta, parametros=()):
        return self.db.execute(consulta.replace("%s", "?"), parametros)

    @contextmanager
    def conectar(self, _dsn):
        with self.db:
            yield self


class EstabilizacionTest(unittest.TestCase):
    def setUp(self):
        self.bd = ConexionEnMemoria()
        self.addCleanup(self.bd.db.close)
        with self.bd.conectar(None) as conn:
            for usuario, rol in (
                ("administrador_prueba", "admin"),
                ("persona_a", "usuario"),
                ("persona_b", "usuario"),
            ):
                ok, _ = seguridad.crear_usuario(conn, usuario, usuario, CLAVE_FICTICIA, rol)
                self.assertTrue(ok)
            self.ids = {u["username"]: u["id"] for u in seguridad.listar_usuarios(conn)}
        self.enterContext(patch.dict(os.environ, {"TESORIQ_DATABASE_URL": "solo-pruebas"}))
        self.enterContext(patch.object(seguridad, "conectar", self.bd.conectar))

    def ingresar(self, usuario):
        app = AppTest.from_file(str(APP)).run()
        app.text_input[0].set_value(usuario)
        app.text_input[1].set_value(CLAVE_FICTICIA)
        self.boton(app, "Ingresar a TESORIQ").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["usuario"], usuario)
        return app

    @staticmethod
    def boton(app, texto):
        return next(boton for boton in app.button if texto in boton.label)

    def abrir(self, app, seccion):
        raiz = {
            "Dashboard": "Inicio",
            "Historial": "Reportes",
            "Usuarios": "Configuración",
            "Tasas BCV": "Configuración",
            "Importar": "Conciliaciones",
            "Conciliación": "Conciliaciones",
            "Partidas pendientes": "Conciliaciones",
            "Reglas": "Conciliaciones",
        }[seccion]
        next(b for b in app.sidebar.button if b.label == raiz).click().run()
        if seccion in {"Usuarios", "Tasas BCV", "Importar", "Partidas pendientes", "Reglas"}:
            next(b for b in app.button if b.label == seccion).click().run()
        self.assertFalse(app.exception)
        return app

    def test_panel_muestra_estados_booleanos(self):
        with self.bd.conectar(None) as conn:
            self.assertTrue(seguridad.cambiar_estado_usuario(
                conn, self.ids["persona_b"], False, self.ids["administrador_prueba"]
            ))
        app = self.abrir(self.ingresar("administrador_prueba"), "Usuarios")
        self.assertFalse(app.exception)
        estados = app.dataframe[0].value.set_index("username")["estado"].to_dict()
        self.assertEqual(estados["persona_a"], "Activo")
        self.assertEqual(estados["persona_b"], "Inactivo")

    def test_permisos_y_revocacion_en_sesion_abierta(self):
        normal = self.ingresar("persona_a")
        self.boton(normal, "Configuración").click().run()
        self.assertNotIn("Usuarios", [boton.label for boton in normal.button])
        admin = self.abrir(self.ingresar("administrador_prueba"), "Usuarios")
        self.assertIn("Usuarios", [boton.label for boton in admin.button])
        selector = next(c for c in admin.selectbox if c.label == "Cuenta a activar/desactivar")
        self.assertFalse(any("administrador_prueba" in opcion for opcion in selector.options))
        with self.bd.conectar(None) as conn:
            admin_id = self.ids["administrador_prueba"]
            self.assertFalse(seguridad.cambiar_estado_usuario(conn, admin_id, False, admin_id))
        selector.set_value(self.ids["persona_a"]).run()
        self.boton(admin, "Desactivar cuenta").click().run()
        normal.run()
        self.assertFalse(admin.exception)
        self.assertFalse(normal.exception)
        self.assertEqual(normal.text_input[0].label, "Usuario")
        normal.text_input[0].set_value("persona_a")
        normal.text_input[1].set_value(CLAVE_FICTICIA)
        self.boton(normal, "Ingresar a TESORIQ").click().run()
        self.assertIn("cuenta inactiva", normal.error[0].value)
        self.boton(admin, "Activar cuenta").click().run()
        self.assertFalse(admin.exception)
        self.ingresar("persona_a")

    def test_historial_ajeno_no_se_muestra_ni_puede_modificarse(self):
        propietario = self.ids["persona_a"]
        registro = {"id_cierre": "cierre-sintetico", "etiqueta": "Cierre privado de prueba"}
        with self.bd.conectar(None) as conn:
            seguridad.guardar_historial(conn, propietario, registro.copy())
            for usuario in ("persona_b", "administrador_prueba"):
                otro = self.ids[usuario]
                with self.subTest(usuario=usuario):
                    self.assertEqual(seguridad.cargar_historial(conn, otro), [])
                    self.assertFalse(seguridad.actualizar_historial(conn, otro, registro))
                    seguridad.eliminar_historial(conn, otro, registro["id_cierre"])
            self.assertEqual(seguridad.cargar_historial(conn, propietario), [registro])

        for usuario in ("persona_b", "administrador_prueba"):
            with self.subTest(vista=usuario):
                app = self.abrir(self.ingresar(usuario), "Historial")
                self.assertFalse(app.exception)
                self.assertTrue(any("No hay conciliaciones guardadas" in aviso.value for aviso in app.info))
                self.assertFalse(any(
                    "Eliminar este registro" in boton.label or "Guardar Cambios" in boton.label
                    for boton in app.button
                ))
                self.assertFalse(app.download_button)

    def test_navegacion_reserva_modulos_pendientes_y_mantiene_accesos(self):
        app = self.ingresar("persona_a")
        self.assertTrue(any("No hay conciliaciones recientes" in aviso.value for aviso in app.info))
        for seccion in (
            "Inteligencia bancaria", "Flujo de efectivo", "Tesorería",
            "Gastos bancarios", "Proyecciones", "Auditoría",
        ):
            with self.subTest(seccion=seccion):
                self.boton(app.sidebar, seccion).click().run()
                self.assertFalse(app.exception)
                self.assertFalse(app.file_uploader)
                self.assertFalse(app.download_button)
        self.abrir(app, "Tasas BCV")
        self.assertTrue(app.file_uploader)
        self.abrir(app, "Reglas")
        self.assertTrue(app.dataframe)
        self.abrir(app, "Partidas pendientes")
        self.assertIn("Partidas pendientes", [boton.label for boton in app.button])
        self.boton(app.sidebar, "Cerrar sesión").click().run()
        self.assertEqual(app.text_input[0].label, "Usuario")

    def test_inicio_conserva_origen_de_las_cifras_y_comparte_la_escala(self):
        registros = (
            ("persona_a", 12, 6),
            ("persona_b", 0, 0),
        )
        with self.bd.conectar(None) as conn:
            for usuario, banco, mayor in registros:
                seguridad.guardar_historial(conn, self.ids[usuario], {
                    "id_cierre": "sintetico",
                    "etiqueta": f"Cierre de {usuario}",
                    "pares_cerrados": 0,
                    "banco_pendiente": banco,
                    "libros_pendiente": mayor,
                    "libros_anulados": 0,
                })
        app = self.ingresar("persona_a")
        html = " ".join(elemento.proto.body for elemento in app.get("html"))
        self.assertIn("Último cierre guardado", html)
        self.assertIn("Cierre de persona_a", html)
        self.assertNotIn("Cierre de persona_b", html)
        self.assertIn('width:66.7%', html)
        self.assertIn('width:33.3%', html)
        sin_pendientes = self.ingresar("persona_b")
        self.assertTrue(any("Sin partidas pendientes" in aviso.value for aviso in sin_pendientes.caption))
        self.assertFalse(any(
            'class="tesoriq-pista"' in elemento.proto.body for elemento in sin_pendientes.get("html")
        ))

    def test_importar_conciliar_guardar_y_reabrir_en_sesion_nueva(self):
        app = self.abrir(self.ingresar("persona_a"), "Importar")
        app.checkbox(key="verificar_saldos_iniciales").set_value(True).run()
        app.number_input(key="saldo_ini_banco").set_value(1000)
        app.number_input(key="saldo_ini_mayor").set_value(990)
        app.checkbox(key="confirmar_captura_saldos").set_value(True).run()
        self.assertEqual(app.session_state["resultado_verificacion_saldos"]["diferencia"], 10.0)
        self.assertTrue(any("Los saldos iniciales no coinciden" in aviso.value for aviso in app.warning))

        archivo_banco = (
            b"Fecha,Descripcion,Referencia,Monto\n"
            b"15/11/2026,Cobro ficticio,A001,1000\n"
            b"15/11/2026,Comision por mantenimiento,A002,-25\n"
        )
        libro = Workbook()
        libro.active.append(["Fecha", "Descripcion", "Referencia", "Monto"])
        libro.active.append(["15/11/2026", "Cobro ficticio", "A001", 1000])
        archivo_mayor = BytesIO()
        libro.save(archivo_mayor)
        libro.close()

        origen = next(c for c in app.selectbox if c.label == "Tipo de documento a importar")
        casos = (
            (origen.options[0], "banco.csv", archivo_banco, 2),
            (origen.options[1], "mayor.xlsx", archivo_mayor.getvalue(), 1),
        )
        for tipo, nombre, datos, total in casos:
            next(c for c in app.selectbox if c.label == origen.label).set_value(tipo).run()
            app.file_uploader[0].upload(nombre, datos).run()
            for campo, columna in (
                ("Fecha", "Fecha"), ("Descripción", "Descripcion"),
                ("Referencia", "Referencia"), ("Monto", "Monto"),
            ):
                next(c for c in app.selectbox if c.label == f"Columna de {campo}").set_value(columna)
            self.boton(app, "Procesar e Importar al Sistema").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any(f"Se importaron {total}" in aviso.value for aviso in app.success))

        self.abrir(app, "Conciliación")
        self.boton(app, "Ejecutar Conciliación Completa").click().run()
        self.assertEqual(app.session_state["resultado_conciliacion"].resumen()["cerrados_C1"], 1)
        self.boton(app, "Guardar en Historial").click().run()
        self.assertFalse(app.exception)

        # AppTest nuevo descarta el estado de sesión y conserva el almacén de prueba.
        self.ingresar("persona_b")
        nueva = self.ingresar("persona_a")
        with patch.object(st, "download_button", wraps=st.download_button) as descarga:
            nueva.button(key="dash_ver_hist_0").click().run()
        self.assertFalse(nueva.exception)
        archivo = next(
            llamada.kwargs["data"] for llamada in descarga.call_args_list
            if "Descargar este Consolidado" in llamada.kwargs["label"]
        )
        exportacion = load_workbook(BytesIO(archivo), read_only=True)
        try:
            encabezado, *filas = list(exportacion["Conciliacion_Consolidada"].values)
            ref = encabezado.index("Banco - Referencia")
            marca = encabezado.index("Marca Conciliación")
            self.assertEqual(
                {fila[ref]: fila[marca] for fila in filas if fila[ref] in {"A001", "A002"}},
                {"A001": "Conciliado (C1)", "A002": "Por conciliar (Banco)"},
            )
        finally:
            exportacion.close()
        self.abrir(nueva, "Dashboard")
        nueva.button(key="dash_retomar_0").click().run()
        self.assertFalse(nueva.exception)
        self.assertEqual(nueva.session_state["resultado_conciliacion"].resumen()["cerrados_C1"], 1)
