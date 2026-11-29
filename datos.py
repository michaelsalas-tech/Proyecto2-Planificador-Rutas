"""Datos sintéticos en metros; coordenadas gráficas esquemáticas."""
from grafo import Grafo, Ubicacion

UBICACIONES = [
    ('A','Entrada',0,0), ('B','Recepción',1,0), ('C','Almacén',2,0), ('D','Subestación',3,0),
    ('E','Seguridad',0,1), ('F','Taller',1,1), ('G','Producción 1',2,1), ('H','Sala de control',3,1),
    ('I','Servicios',0,2), ('J','Bombas',1,2), ('K','Producción 2',2,2), ('L','Despacho',3,2),
]
CONEXIONES = [
    ('A','B',30), ('B','C',40), ('C','D',35),
    ('E','F',25), ('F','G',30), ('G','H',25),
    ('I','J',20), ('J','K',35), ('K','L',30),
    ('A','E',25), ('E','I',45), ('B','F',20), ('F','J',35),
    ('C','G',25), ('G','K',20), ('D','H',30), ('H','L',40),
]

def crear_grafo():
    grafo = Grafo()
    for datos in UBICACIONES:
        grafo.agregar_ubicacion(Ubicacion(*datos))
    for datos in CONEXIONES:
        grafo.agregar_conexion(*datos)
    return grafo
