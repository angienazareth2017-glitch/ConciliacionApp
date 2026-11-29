"""Controles sintéticos reproducibles del motor de conciliación existente."""
from datetime import date
from decimal import Decimal
import unittest

from conciliar import Movimiento, conciliar


def movimiento(id_, origen, dia, importe, referencia=""):
    return Movimiento(id_, origen, date(2026, 1, dia), Decimal(importe), "Transferencia sintética", referencia)


class ConciliacionRegresionTest(unittest.TestCase):
    def test_c1_fecha_importe_y_referencia(self):
        resultado = conciliar((movimiento("B1", "banco", 1, "100", "100001"),),
                              (movimiento("L1", "libros", 1, "100", "100001"),))
        self.assertEqual([p.regla for p in resultado.pares], ["C1"])
        self.assertFalse(resultado.sugerencias)

    def test_c2_tolerancia_de_fecha(self):
        resultado = conciliar((movimiento("B2", "banco", 1, "200", "200001"),),
                              (movimiento("L2", "libros", 3, "200", "200001"),))
        self.assertEqual([p.regla for p in resultado.pares], ["C2"])
        self.assertFalse(resultado.sugerencias)

    def test_c3_importe_aproximado(self):
        resultado = conciliar((movimiento("B3", "banco", 1, "300", "300001"),),
                              (movimiento("L3", "libros", 1, "300.50", "300001"),))
        self.assertFalse(resultado.pares)
        self.assertEqual([s.regla for s in resultado.sugerencias], ["C3"])
        self.assertEqual(resultado.sugerencias[0].diferencia_monto, Decimal("-0.50"))

    def test_c4_agrupacion_de_partidas(self):
        resultado = conciliar((movimiento("B4", "banco", 1, "400"),),
                              (movimiento("L4a", "libros", 1, "154"), movimiento("L4b", "libros", 1, "246")))
        self.assertFalse(resultado.pares)
        self.assertEqual([s.regla for s in resultado.sugerencias], ["C4"])
        self.assertEqual(len(resultado.sugerencias[0].libros), 2)
        self.assertEqual(resultado.sugerencias[0].diferencia_monto, Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
