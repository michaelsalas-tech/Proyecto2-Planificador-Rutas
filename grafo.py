"""Modelo no dirigido y ponderado de una instalación industrial."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Ubicacion:
    codigo: str
    nombre: str
    x: float
    y: float

@dataclass
class Conexion:
    origen: str
    destino: str
    distancia: float
    bloqueada: bool = False

class Grafo:
    def __init__(self):
        self.ubicaciones = {}
        self.conexiones = {}

    def agregar_ubicacion(self, ubicacion):
        if not ubicacion.codigo or ubicacion.codigo in self.ubicaciones:
            raise ValueError('Código vacío o repetido.')
        self.ubicaciones[ubicacion.codigo] = ubicacion

    @staticmethod
    def validar_distancia(distancia):
        try:
            valor = float(distancia)
        except (ValueError, TypeError):
            raise ValueError('Ingrese una distancia numérica.') from None
        if not isfinite(valor) or valor < 0:
            raise ValueError('La distancia debe ser finita y no negativa.')
        return valor

    def agregar_conexion(self, a, b, distancia):
        if a not in self.ubicaciones or b not in self.ubicaciones or a == b:
            raise ValueError('Extremos de conexión inválidos.')
        clave = tuple(sorted((a, b)))
        if clave in self.conexiones:
            raise ValueError('Conexión repetida.')
        self.conexiones[clave] = Conexion(*clave, self.validar_distancia(distancia))

    def cambiar_distancia(self, clave, distancia):
        self.conexiones[clave].distancia = self.validar_distancia(distancia)

    def bloquear(self, clave, estado=True):
        self.conexiones[clave].bloqueada = bool(estado)

    def vecinos(self):
        ady = {n: [] for n in self.ubicaciones}
        for c in self.conexiones.values():
            if not c.bloqueada:
                ady[c.origen].append((c.destino, c.distancia))
                ady[c.destino].append((c.origen, c.distancia))
        return ady
