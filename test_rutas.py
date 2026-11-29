import unittest
from math import isinf
from datos import crear_grafo
from dijkstra import Dijkstra

class PruebasRutas(unittest.TestCase):
    def setUp(self):
        self.g = crear_grafo(); self.d = Dijkstra()

    def test_normal(self):
        r = self.d.calcular(self.g,'A','D')
        self.assertEqual(r.ruta,('A','B','C','D'))
        self.assertEqual(r.distancia,105)

    def test_bloqueo_y_reapertura(self):
        self.g.bloquear(('B','C'))
        r = self.d.calcular(self.g,'A','D')
        self.assertIn(r.ruta, (('A','B','F','G','H','D'), ('A','E','F','G','H','D')))
        self.assertEqual(r.distancia,135)
        self.g.bloquear(('B','C'),False)
        self.assertEqual(self.d.calcular(self.g,'A','D').distancia,105)

    def test_sin_ruta(self):
        self.g.bloquear(('C','D')); self.g.bloquear(('D','H'))
        r = self.d.calcular(self.g,'A','D')
        self.assertEqual(r.ruta,()); self.assertTrue(isinf(r.distancia))

    def test_mismo_extremo(self):
        r = self.d.calcular(self.g,'A','A')
        self.assertEqual(r.ruta,('A',)); self.assertEqual(r.distancia,0)

    def test_entrada_invalida(self):
        for v in (-1,'abc','nan','inf'):
            with self.subTest(v=v),self.assertRaises(ValueError):
                self.g.cambiar_distancia(('A','B'),v)
        self.assertEqual(self.g.conexiones[('A','B')].distancia,30)
        with self.assertRaises(ValueError): self.d.calcular(self.g,'Z','D')

    def test_editar_peso(self):
        self.g.cambiar_distancia(('A','B'),0)
        self.assertEqual(self.d.calcular(self.g,'A','D').distancia,75)

if __name__ == '__main__': unittest.main()
