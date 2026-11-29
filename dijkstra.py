"""Dijkstra implementado con una cola de prioridad (heapq)."""
from dataclasses import dataclass
from math import inf
from heapq import heappop, heappush

@dataclass(frozen=True)
class Resultado:
    ruta: tuple
    distancia: float
    visitados: tuple

class Dijkstra:
    def calcular(self, grafo, origen, destino):
        if origen not in grafo.ubicaciones or destino not in grafo.ubicaciones:
            raise ValueError('Seleccione un origen y un destino válidos.')
        ady = grafo.vecinos()
        dist = {n: inf for n in ady}
        previo = {}
        dist[origen] = 0
        cola = [(0, origen)]
        visitados = []
        while cola:
            costo, actual = heappop(cola)
            if costo != dist[actual]:
                continue
            visitados.append(actual)
            if actual == destino:
                ruta = [destino]
                while ruta[-1] != origen:
                    ruta.append(previo[ruta[-1]])
                return Resultado(tuple(reversed(ruta)), costo, tuple(visitados))
            for vecino, peso in ady[actual]:
                nuevo = costo + peso
                if nuevo < dist[vecino]:
                    dist[vecino] = nuevo
                    previo[vecino] = actual
                    heappush(cola, (nuevo, vecino))
        return Resultado((), inf, tuple(visitados))
