# Proyecto 2 | Planificador de rutas para inspecciones técnicas

Aplicación de escritorio en Python con interfaz gráfica Tkinter que modela una instalación industrial como un grafo no dirigido y ponderado en metros, y calcula la ruta de distancia mínima entre dos ubicaciones mediante el algoritmo de Dijkstra. Permite además bloquear o habilitar conexiones, modificar su distancia en metros y restaurar la red original durante la sesión.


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
- Aleja: modelo de grafo y datos.
- Maicol: algoritmo de Dijkstra y justificación.
- Santiago: interfaz gráfica e integración.
- Maicol: pruebas, documentación y coordinación de la demostración.

Se utilizó ChatGPT para crear una base de código, diseñar la interfaz y preparar pruebas. Durante la revisión se corrigió una expectativa de prueba que ignoraba el empate entre dos rutas de 135 m. El equipo debe revisar, ejecutar y modificar el código, registrar sus propias contribuciones y documentar cualquier corrección adicional. No se atribuye a integrantes ninguna contribución que aún no hayan realizado.


---

##  DEPENDENCIAS

El proyecto **no utiliza librerías externas** (no requiere instalar paquetes con `pip` ni conexión a internet).

Todas las dependencias empleadas pertenecen a la biblioteca estándar de Python:

* `tkinter` (`ttk`, `messagebox`): interfaz gráfica de usuario (`interfaz.py`).
* `dataclasses`: definición de estructuras de datos en `grafo.py` y `dijkstra.py`.
* `heapq`: cola de prioridad para el algoritmo de Dijkstra (`dijkstra.py`).
* `math`: validación de distancias finitas y manejo de infinito (`grafo.py`, `dijkstra.py`, `test_rutas.py`).
* `os` y `sys`: resolución de la ruta del proyecto al iniciar (`main.py`).
* `unittest`: pruebas unitarias incluidas (`test_rutas.py`).

**Instalación:**
* No es necesario ejecutar ningún comando de instalación de dependencias externas.
* En Windows, `tkinter` viene incluido en la instalación estándar de Python. En sistemas Linux basados en Debian/Ubuntu, si `tkinter` no estuviera disponible, puede instalarse con:

```bash
sudo apt install python3-tk
```

---

##  EJECUCIÓN DE LA APLICACIÓN

* **Versión de Python requerida:** Python **3.7 o superior** con soporte para Tkinter (compatible con `@dataclass` y el uso de diccionarios ordenados; verificado en Python 3.8.10).
* **Abrir una terminal en la carpeta del proyecto:** abre PowerShell, Símbolo del sistema (CMD) o una terminal y navega hasta la carpeta raíz del repositorio (donde se encuentra `main.py`):

```bash
cd ruta/a/Proyecto2-Planificador-Rutas
```

* **Comando exacto para ejecutar la aplicación:**

```bash
python main.py
```

*(En Windows también puede ejecutarse `py main.py` si está disponible el lanzador de Python, o abrir el archivo `ejecutar.bat`).*

* **Cómo iniciar el programa:** al ejecutar el comando anterior se abrirá automáticamente la ventana **Planificador de rutas | Inspecciones técnicas**, que carga la red industrial y muestra una ruta mínima inicial calculada.

---

## DATOS DE PRUEBA

* **Origen de los datos:** las ubicaciones y conexiones ya vienen **incluidas directamente en el código** dentro del archivo `datos.py` (no es necesario cargar archivos externos ni ejecutar scripts aparte para generarlos).
* **Cómo se cargan:** `datos.py` define la lista `UBICACIONES` (12 puntos industriales identificados de la `A` a la `L`, con nombre y coordenadas esquemáticas) y la lista `CONEXIONES` (17 tramos bidireccionales con su distancia en metros). Al iniciar la aplicación, la función `crear_grafo()` construye automáticamente el grafo en memoria con estos datos.
* **Cómo utilizarlos para probar el programa:**
  1. Selecciona un **Origen** y un **Destino** en los menús desplegables y pulsa **Calcular ruta mínima** (la ruta se actualiza también al cambiar la selección).
  2. Selecciona cualquier conexión en la tabla lateral o haciendo clic sobre ella en el mapa para probar **Bloquear / habilitar** (simular cierres de paso) o **Cambiar metros** (editar el peso del tramo).
  3. Usa **Restaurar red original** para restablecer todas las conexiones y distancias iniciales definidas en `datos.py`.
