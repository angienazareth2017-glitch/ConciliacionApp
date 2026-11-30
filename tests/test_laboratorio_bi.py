"""Pruebas de presentación del laboratorio con los fixtures BI-03."""
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


APP = Path(__file__).resolve().parents[1] / "laboratorio_bi.py"


class LaboratorioBITest(unittest.TestCase):
    def abrir(self):
        app = AppTest.from_file(str(APP)).run()
        self.assertFalse(app.exception)
        return app

    @staticmethod
    def html(app):
        return "\n".join(elemento.proto.body for elemento in app.get("html"))

    def test_las_tres_modalidades_muestran_controles_del_oraculo(self):
        app = self.abrir()
        for modo, cantidad, importe, saldo, reparto in (
            ("M1", 4, "1.000,00", "785,00", ("1 · −15,00", "3 · 800,00", "0 · 0,00")),
            ("M2", 12, "1.815,00", "278,00", ("9 · 548,00", "2 · −200,00", "1 · −70,00")),
            ("M3", 12, "1.815,00", "278,00", ("9 · −522,00", "3 · 800,00", "0 · 0,00")),
        ):
            with self.subTest(modo=modo):
                app.sidebar.radio(key="bi_modalidad").set_value(modo).run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.dataframe[0].value), cantidad)
                html = self.html(app)
                self.assertIn(f"{modo} ·", html)
                for esperado in (importe, saldo, *reparto):
                    self.assertIn(esperado, html)
                self.assertIn("Laboratorio sintético · Solo lectura", html)

    def test_la_revision_de_identidad_es_independiente_del_total_firmado(self):
        app = self.abrir()
        app.sidebar.radio(key="bi_modalidad").set_value("M1").run()
        self.assertIn("0 observaciones fuera del total firmado", self.html(app))
        app.sidebar.checkbox(key="bi_solapamiento").check().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe[0].value), 4)
        self.assertNotIn("BN-001", app.dataframe[0].value["Movimiento"].tolist())
        html = self.html(app)
        self.assertIn("1 observación fuera del total firmado", html)
        self.assertIn("1.000,00 VES", html)
        self.assertIn("785,00", html)
        self.assertTrue(any("BN-001" in bloque.value for bloque in app.text))
        self.assertTrue(any("Candidatos: B-00001" in bloque.value for bloque in app.caption))

    def test_filtros_conservan_total_y_recuperan_estado_vacio(self):
        app = self.abrir()
        app.multiselect[0].set_value(["sin_clasificar"]).run()
        self.assertEqual(app.dataframe[0].value["Movimiento"].tolist(), ["BN-006", "BN-007"])
        self.assertIn("278,00", self.html(app))
        app.selectbox[0].set_value("Entradas").run()
        self.assertFalse(app.dataframe)
        self.assertTrue(any("Ningún movimiento" in aviso.value for aviso in app.info))
        app.multiselect[0].set_value([]).run()
        app.text_input[0].set_value("0007").run()
        self.assertFalse(app.exception)
        tabla = app.dataframe[0].value
        self.assertEqual(tabla["Movimiento"].tolist(), ["BN-001"])
        self.assertEqual(tabla["Importe VES"].tolist(), [1000.0])
        self.assertEqual(tabla["Referencia"].tolist(), ["0007"])

    def test_importe_es_numerico_en_la_tabla_y_mantiene_el_control_decimal(self):
        app = self.abrir()
        tabla = app.dataframe[0].value
        self.assertEqual(tabla["Importe VES"].dtype.kind, "f")
        self.assertEqual(tabla.sort_values("Importe VES").head(3)["Importe VES"].tolist(),
                         [-500.0, -300.0, -240.0])
        self.assertEqual(tabla["Importe VES"].sum(), 278.0)
        self.assertIn("278,00", self.html(app))

    def test_evidencia_y_estados_independientes(self):
        app = self.abrir()
        html = self.html(app)
        for valor in ("Evaluación · En revisión", "Confirmación · Sin confirmar",
                      "Conciliación · Sin evaluar", "Mayor analítico · R-CTB", "Extracto bancario · R-NOM"):
            self.assertIn(valor, html)
        self.assertTrue(any("categorías incompatibles" in aviso.value for aviso in app.warning))
        app.text_input[0].set_value("0007").run()
        html = self.html(app)
        self.assertIn("Evaluación · Con sugerencia", html)
        self.assertIn("Mayor analítico · R-CTB", html)
        self.assertTrue(any("Cobranza a clientes" in texto.value for texto in app.caption))
        self.assertTrue(any("Confianza · Alta" in texto.value for texto in app.caption))
        self.assertEqual(app.dataframe[0].value["Confirmación"].tolist(), ["Sin confirmar"])
        self.assertTrue(app.json)

    def test_controles_solo_lectura(self):
        app = self.abrir()
        self.assertFalse(app.button)
        self.assertFalse(app.file_uploader)
        self.assertFalse(app.download_button)
        self.assertFalse(app.get("data_editor"))
        self.assertTrue(all(app.dataframe[0].value["Confirmación"] == "Sin confirmar"))
