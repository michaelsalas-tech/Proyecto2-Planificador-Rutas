"""Modelo no dirigido y ponderado de una instalación industrial."""
# ==============================================================================
# 1. IMPORTACIONES
# ==============================================================================
# dataclass: decorador para definir clases enfocadas en almacenar datos con
# menos código repetitivo (genera __init__, __repr__ y comparaciones).
# isfinite: función matemática que verifica que una distancia sea un número real
# finito (descarta valores infinitos o NaN que romperían el cálculo de rutas).
from dataclasses import dataclass
from math import isfinite

# ==============================================================================
# 2. DEFINICIÓN DE LAS UBICACIONES (NODOS DEL GRAFO)
# ==============================================================================
# Representa cada punto o área de inspección dentro de la instalación industrial.
# Se declara con frozen=True (inmutable) para evitar alteraciones accidentales
# en su código identificador o coordenadas una vez creada la ubicación:
# - codigo: identificador corto único del nodo (por ejemplo, 'A', 'B').
# - nombre: nombre descriptivo de la zona industrial.
# - x, y: coordenadas esquemáticas usadas para ubicar el nodo en la interfaz.
@dataclass(frozen=True)
class Ubicacion:
    codigo: str
    nombre: str
    x: float
    y: float

# ==============================================================================
# 3. DEFINICIÓN DE LAS CONEXIONES (ARISTAS DEL GRAFO)
# ==============================================================================
# Modela cada tramo o pasillo bidireccional que comunica dos ubicaciones.
# A diferencia de Ubicacion, esta clase es mutable porque durante la ejecución
# del programa el usuario puede cambiar su distancia o bloquear/habilitar el paso:
# - origen, destino: códigos de los dos nodos extremos de la conexión.
# - distancia: peso numérico de la arista en metros (siempre >= 0 y finito).
# - bloqueada: bandera booleana (False = disponible, True = tramo cerrado).
@dataclass
class Conexion:
    origen: str
    destino: str
    distancia: float
    bloqueada: bool = False

# ==============================================================================
# 4. CLASE GRAFO: ESTRUCTURA, VALIDACIÓN Y GESTIÓN DE LA RED INDUSTRIAL
# ==============================================================================
# Modela la planta completa como un grafo no dirigido y ponderado, almacenando
# sus nodos y aristas en diccionarios y exponiendo operaciones para construir,
# modificar y consultar la red disponible para el algoritmo de Dijkstra.
class Grafo:
    # Constructor del grafo: inicializa los dos diccionarios que mantienen el
    # estado de la red:
    # - self.ubicaciones: mapea codigo -> objeto Ubicacion.
    # - self.conexiones: mapea tupla ordenada (a, b) -> objeto Conexion.
    def __init__(self):
        self.ubicaciones = {}
        self.conexiones = {}

    # Registra una nueva Ubicacion en el grafo.
    # Recibe: un objeto Ubicacion.
    # Validación: impide códigos vacíos o repetidos lanzando ValueError.
    # Resultado: almacena la ubicación en self.ubicaciones usando su código.
    def agregar_ubicacion(self, ubicacion):
        if not ubicacion.codigo or ubicacion.codigo in self.ubicaciones:
            raise ValueError('Código vacío o repetido.')
        self.ubicaciones[ubicacion.codigo] = ubicacion

    # Método estático auxiliar para validar los pesos (distancias) de las aristas.
    # Recibe: un valor numérico o cadena convertible a float.
    # Proceso: convierte el dato a flotante y comprueba que sea finito y >= 0,
    # condición indispensable para que el algoritmo de Dijkstra sea correcto.
    # Resultado: retorna la distancia validada como float o lanza ValueError.
    @staticmethod
    def validar_distancia(distancia):
        try:
            valor = float(distancia)
        except (ValueError, TypeError):
            raise ValueError('Ingrese una distancia numérica.') from None
        if not isfinite(valor) or valor < 0:
            raise ValueError('La distancia debe ser finita y no negativa.')
        return valor

    # Crea una conexión bidireccional entre dos ubicaciones existentes.
    # Recibe: códigos de los extremos 'a' y 'b', y la 'distancia' en metros.
    # Proceso: verifica que ambos nodos existan y sean distintos (sin lazos),
    # ordena la pareja (a, b) como clave única para representar un grafo no
    # dirigido, evita aristas duplicadas, valida el peso y guarda la Conexion.
    def agregar_conexion(self, a, b, distancia):
        if a not in self.ubicaciones or b not in self.ubicaciones or a == b:
            raise ValueError('Extremos de conexión inválidos.')
        clave = tuple(sorted((a, b)))
        if clave in self.conexiones:
            raise ValueError('Conexión repetida.')
        self.conexiones[clave] = Conexion(*clave, self.validar_distancia(distancia))

    # Modifica la distancia en metros de una conexión ya registrada.
    # Recibe: la tupla 'clave' que identifica la arista y la nueva 'distancia'.
    # Resultado: valida el peso con validar_distancia() y actualiza la arista.
    def cambiar_distancia(self, clave, distancia):
        self.conexiones[clave].distancia = self.validar_distancia(distancia)

    # Cambia el estado de disponibilidad (bloqueada o habilitada) de una arista.
    # Recibe: la tupla 'clave' de la conexión y 'estado' (True para bloquear,
    # False para habilitar).
    # Resultado: actualiza el atributo booleano bloqueada en la Conexion.
    def bloquear(self, clave, estado=True):
        self.conexiones[clave].bloqueada = bool(estado)

    # Construye y retorna la lista de adyacencia activa para recorrer el grafo.
    # Recibe: no requiere parámetros (usa el estado actual de self).
    # Proceso: crea una lista vacía por cada ubicación y recorre todas las
    # conexiones; si la conexión NO está bloqueada, agrega el enlace en ambos
    # sentidos (origen -> destino y destino -> origen) con su distancia.
    # Resultado: diccionario {codigo_nodo: [(codigo_vecino, distancia), ...]}
    # consumido directamente por el algoritmo de Dijkstra.
    def vecinos(self):
        ady = {n: [] for n in self.ubicaciones}
        for c in self.conexiones.values():
            if not c.bloqueada:
                ady[c.origen].append((c.destino, c.distancia))
                ady[c.destino].append((c.origen, c.distancia))
        return ady
