# Proyecto 2 | Planificador de rutas para inspecciones técnicas

Aplicación didáctica en Python para encontrar caminos mínimos en una instalación industrial ficticia. Modela 12 ubicaciones y 17 conexiones bidireccionales con pesos en metros. Las posiciones del dibujo son esquemáticas, no representan una escala física. Los bloqueos y cambios de peso duran durante la sesión.

## Ejecutar

Requisitos: Python 3.10 o posterior con Tkinter (incluido normalmente en el instalador oficial de Python para Windows). No requiere paquetes externos ni internet. En Debian/Ubuntu puede ser necesario instalar `python3-tk`.

Desde la carpeta que contiene `main.py`:

```bash
python main.py
```

En Windows también se puede usar `py main.py`. Seleccione origen y destino, calcule y seleccione una conexión en la tabla o en el dibujo. Use **Bloquear / habilitar** para cambiar su disponibilidad o **Cambiar metros** para modificar su peso. La ruta se recalcula automáticamente. **Restaurar red original** recupera todos los pesos y habilita los caminos.

## Arquitectura orientada a objetos

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Punto de entrada |
| `grafo.py` | Clases Ubicacion, Conexion y Grafo; validación y lista de adyacencia |
| `datos.py` | Datos sintéticos de la planta |
| `dijkstra.py` | Clases Dijkstra y Resultado; cálculo de ruta |
| `interfaz.py` | Clase Aplicacion; controles y dibujo |
| `tests/test_rutas.py` | Pruebas automatizadas |

## Algoritmo

1. Inicializar todas las distancias en infinito y la del origen en cero.
2. Extraer de una cola de prioridad el nodo de menor distancia acumulada.
3. Para cada vecino disponible, evaluar si pasar por el nodo actual mejora la distancia conocida. Si mejora, guardar distancia y predecesor.
4. Al extraer el destino, reconstruir la ruta desde sus predecesores. Si se agota la cola, no existe ruta.

Las conexiones bloqueadas se excluyen de la lista de adyacencia. Los pesos deben ser finitos y no negativos. La complejidad temporal con heap binario y entradas obsoletas descartadas es O((V+E) log(V+E)); para un grafo simple equivale a O((V+E) log V). La memoria es O(V+E). Si hay varias rutas mínimas, se devuelve una de ellas.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Resultados observados al ejecutar las seis pruebas automatizadas en el entorno de desarrollo:

| Caso | Operación | Esperado y observado |
|---|---|---|
| Normal | A → D, red original | A-B-C-D, 105 m |
| Restricción | Bloquear B-C | 135 m; A-E-F-G-H-D (también existe A-B-F-G-H-D con igual costo) |
| Reapertura | Habilitar B-C | 105 m |
| Límite | Bloquear C-D y D-H | Sin ruta |
| Límite | A → A | 0 m |
| Inválido | Peso -1, abc, nan, inf; nodo Z | ValueError, sin modificar el peso anterior |
| Edición | A-B = 0 | 75 m |

Se verificó también el arranque de la GUI, el bloqueo, el caso sin ruta y la restauración mediante una sesión gráfica de prueba. Cada integrante debe repetir y comprender estas verificaciones en su equipo antes de sustentar.

## Colaboración y uso de IA

Propuesta de responsabilidades (completar con nombres y contribuciones reales):
- Integrante 1: modelo de grafo y datos.
- Integrante 2: algoritmo de Dijkstra y justificación.
- Integrante 3: interfaz gráfica e integración.
- Integrante 4: pruebas, documentación y coordinación de la demostración.

Se utilizó ChatGPT para crear una base de código, diseñar la interfaz y preparar pruebas. Durante la revisión se corrigió una expectativa de prueba que ignoraba el empate entre dos rutas de 135 m. El equipo debe revisar, ejecutar y modificar el código, registrar sus propias contribuciones y documentar cualquier corrección adicional. No se atribuye a integrantes ninguna contribución que aún no hayan realizado.

Crear un repositorio GitHub compartido, incluir estos archivos, invitar a los cuatro integrantes y al usuario **DnelZpt**, tal como exige el enunciado. Cada integrante debe realizar contribuciones auténticas. No se ha creado ni publicado el repositorio desde este proyecto.

## Sustentación (máximo 15 minutos, incluidas preguntas)

Propuesta: problema y grafo (2 min), Dijkstra (3 min), arquitectura y GUI (2 min), demostración de casos normal, bloqueado, sin ruta e inválido (4 min), pruebas, IA y contribuciones reales (1 min), preguntas (3 min). Ejecutar la aplicación en vivo; las capturas no sustituyen la demostración.
