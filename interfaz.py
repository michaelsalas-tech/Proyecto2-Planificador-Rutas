"""Interfaz gráfica en Tkinter para el Planificador de Rutas.

Este módulo implementa únicamente la capa de presentación e interacción con el
usuario. No contiene la lógica del grafo ni el algoritmo de búsqueda: delega el
modelo de la red al módulo ``datos`` (``crear_grafo``) y el cálculo de caminos
mínimos a la clase ``Dijkstra`` del módulo ``dijkstra``.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datos import crear_grafo
from dijkstra import Dijkstra

# Paleta de colores usada de forma uniforme en la ventana, tabla, leyenda y mapa.
BG = '#eef3f8'     # Fondo general de la interfaz
INK = '#172b42'    # Texto principal y encabezado superior
MUTED = '#52677b'  # Texto secundario y conexiones disponibles en la leyenda
BLUE = '#285b89'   # Botón principal y nodos fuera de la ruta mínima
GREEN = '#087f5b'  # Ruta mínima resaltada (nodos, aristas y distancia total)
RED = '#c33e44'    # Conexiones bloqueadas (en tabla, mapa y leyenda)

class Aplicacion(tk.Tk):
    """Ventana principal de la aplicación de planificación de rutas.

    Conecta los controles de Tkinter con el modelo ``Grafo`` (creado mediante
    ``crear_grafo``) y el buscador ``Dijkstra``. Permite elegir origen y destino,
    consultar la ruta óptima, bloquear/habilitar tramos, editar distancias en
    metros y restaurar la red inicial, mostrando resultados numéricos, textuales
    y visuales sobre un lienzo esquemático.
    """

    def __init__(self):
        """Inicializa la ventana, el grafo, el algoritmo y el estado reactivo."""
        super().__init__()
        self.title('Planificador de rutas | Inspecciones técnicas')
        self.geometry('1200x740')
        self.minsize(1000, 650)
        self.configure(bg=BG)

        # Conexión con el modelo de datos (Grafo) y el algoritmo de Dijkstra.
        self.grafo = crear_grafo()
        self.algoritmo = Dijkstra()
        self.resultado = None

        # Diccionario que relaciona la etiqueta visible ('A — Entrada') con su código ('A').
        self.nombres = {f'{u.codigo} — {u.nombre}': u.codigo for u in self.grafo.ubicaciones.values()}

        # Variables de Tkinter enlazadas a los selectores, entrada de peso y panel de resultados.
        self.origen = tk.StringVar(value=next(iter(self.nombres)))
        self.destino = tk.StringVar(value=list(self.nombres)[3])
        self.peso = tk.StringVar()
        self.distancia = tk.StringVar(value='—')
        self.estado = tk.StringVar(value='Seleccione origen y destino.')
        self.detalle = tk.StringVar(value='')

        # Construcción de la interfaz, carga inicial de conexiones y primer cálculo de ruta.
        self._crear_widgets()
        self._actualizar_tabla()
        self.calcular()

    def _crear_widgets(self):
        """Construye y organiza las secciones visuales y controles de la ventana.

        Estructura la interfaz en tres bloques funcionales:
        - Encabezado superior con título y subtítulo del sistema.
        - Panel lateral izquierdo con las secciones 01 (Configurar recorrido) y
          02 (Gestionar conexiones).
        - Panel principal derecho con la sección 03 (Red de la instalación),
          leyenda de colores y tarjeta inferior de resultados.
        """
        # Configuración de estilos ttk para mantener coherencia tipográfica y cromática.
        estilo = ttk.Style(self)
        estilo.theme_use('clam')
        estilo.configure('TFrame', background=BG)
        estilo.configure('TLabel', background=BG, foreground=INK, font=('Segoe UI',10))
        estilo.configure('TButton', font=('Segoe UI',10), padding=7)
        estilo.configure('Accent.TButton', background=BLUE, foreground='white')
        estilo.map('Accent.TButton', background=[('active','#3475aa')], foreground=[('active','white')])
        estilo.configure('Treeview', rowheight=26, font=('Segoe UI',9))
        estilo.configure('Treeview.Heading', font=('Segoe UI',9,'bold'))

        # Encabezado superior fijo de la aplicación.
        encabezado = tk.Frame(self,bg=INK,padx=22,pady=14)
        encabezado.pack(fill='x')
        tk.Label(encabezado,text='PLANIFICADOR DE RUTAS',bg=INK,fg='white',font=('Segoe UI',20,'bold')).pack(anchor='w')
        tk.Label(encabezado,text='Inspecciones técnicas  /  Grafo industrial  /  Dijkstra',bg=INK,fg='#b7cde0',font=('Segoe UI',10)).pack(anchor='w')

        # Contenedor principal dividido en columna 0 (controles) y columna 1 (mapa y resultados).
        cuerpo = ttk.Frame(self,padding=14); cuerpo.pack(fill='both',expand=True)
        cuerpo.columnconfigure(1,weight=1); cuerpo.rowconfigure(0,weight=1)

        # Panel lateral izquierdo: configuración de ruta y edición de conexiones.
        lateral = ttk.Frame(cuerpo,padding=(0,0,12,0)); lateral.grid(row=0,column=0,sticky='ns')

        # Sección 01: Selectores de origen/destino y botón para ejecutar Dijkstra.
        ttk.Label(lateral,text='01  Configurar recorrido',font=('Segoe UI',13,'bold')).pack(anchor='w',pady=(0,8))
        for nombre,var in [('Origen',self.origen),('Destino',self.destino)]:
            ttk.Label(lateral,text=nombre).pack(anchor='w')
            # Combobox de solo lectura; al cambiar de ubicación recalcula automáticamente la ruta.
            combo = ttk.Combobox(lateral,textvariable=var,values=list(self.nombres),state='readonly',width=27)
            combo.pack(fill='x',pady=(2,7)); combo.bind('<<ComboboxSelected>>',lambda e:self.calcular())
        ttk.Button(lateral,text='Calcular ruta mínima',style='Accent.TButton',command=self.calcular).pack(fill='x',pady=(0,12))

        # Sección 02: Tabla de aristas y controles para bloquear, habilitar, editar peso o restaurar.
        ttk.Label(lateral,text='02  Gestionar conexiones',font=('Segoe UI',13,'bold')).pack(anchor='w',pady=(0,7))
        tabla_frame = ttk.Frame(lateral); tabla_frame.pack(fill='both',expand=True)
        self.tabla = ttk.Treeview(tabla_frame,columns=('conexion','peso','estado'),show='headings',height=8,selectmode='browse')
        for col,label,w in [('conexion','Conexión',87),('peso','Metros',65),('estado','Estado',90)]:
            self.tabla.heading(col,text=label); self.tabla.column(col,width=w,anchor='center',stretch=False)
        scroll = ttk.Scrollbar(tabla_frame,orient='vertical',command=self.tabla.yview); self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.pack(side='left',fill='both',expand=True); scroll.pack(side='right',fill='y')
        self.tabla.tag_configure('cerrada',foreground=RED)
        # Al seleccionar una fila se carga su peso; con doble clic se alterna su bloqueo.
        self.tabla.bind('<<TreeviewSelect>>',self._seleccionar)
        self.tabla.bind('<Double-1>',lambda e:self.alternar())
        ttk.Button(lateral,text='Bloquear / habilitar',command=self.alternar).pack(fill='x',pady=(6,3))
        fila = ttk.Frame(lateral); fila.pack(fill='x',pady=3)
        ttk.Entry(fila,textvariable=self.peso,width=9).pack(side='left',fill='x',expand=True)
        ttk.Button(fila,text='Cambiar metros',command=self.editar).pack(side='right',padx=(5,0))
        ttk.Button(lateral,text='Restaurar red original',command=self.restaurar).pack(fill='x',pady=(3,0))

        # Panel principal derecho: visualización del grafo y resumen de resultados.
        principal = ttk.Frame(cuerpo); principal.grid(row=0,column=1,sticky='nsew')
        principal.rowconfigure(1,weight=1); principal.columnconfigure(0,weight=1)

        # Sección 03: Lienzo interactivo del grafo; se redibuja al redimensionar la ventana.
        ttk.Label(principal,text='03  Red de la instalación',font=('Segoe UI',13,'bold')).grid(row=0,column=0,sticky='w',pady=(0,7))
        self.canvas = tk.Canvas(principal,bg='white',highlightthickness=1,highlightbackground='#d2dce6')
        self.canvas.grid(row=1,column=0,sticky='nsew'); self.canvas.bind('<Configure>',lambda e:self.dibujar())

        # Leyenda visual que explica el código de color y estilo de las conexiones.
        leyenda = ttk.Frame(principal); leyenda.grid(row=2,column=0,sticky='ew',pady=6)
        for texto,color in [('— Disponible',MUTED),('— Ruta mínima',GREEN),('– – Bloqueada',RED)]:
            tk.Label(leyenda,text=texto,bg=BG,fg=color,font=('Segoe UI',10,'bold')).pack(side='left',padx=(0,16))

        # Tarjeta inferior de resultados: distancia total, secuencia de códigos y detalle textual.
        resultado = tk.Frame(principal,bg='white',padx=12,pady=9,highlightthickness=1,highlightbackground='#d2dce6'); resultado.grid(row=3,column=0,sticky='ew')
        bloque = tk.Frame(resultado,bg='white'); bloque.pack(side='left',padx=(0,18))
        tk.Label(bloque,text='DISTANCIA TOTAL',bg='white',fg=MUTED,font=('Segoe UI',9,'bold')).pack(anchor='w')
        tk.Label(bloque,textvariable=self.distancia,bg='white',fg=GREEN,font=('Segoe UI',24,'bold')).pack(anchor='w')
        texto = tk.Frame(resultado,bg='white'); texto.pack(side='left',fill='both',expand=True)
        tk.Label(texto,textvariable=self.estado,bg='white',fg=INK,font=('Segoe UI',11,'bold'),wraplength=510,justify='left').pack(anchor='w')
        tk.Label(texto,textvariable=self.detalle,bg='white',fg=MUTED,font=('Segoe UI',10),wraplength=510,justify='left').pack(anchor='w')

    def _actualizar_tabla(self):
        """Sincroniza la tabla ``Treeview`` con las conexiones actuales del grafo.

        Conserva la fila seleccionada si sigue existiendo y marca visualmente en
        rojo (etiqueta ``cerrada``) aquellas conexiones bloqueadas.
        """
        seleccion = self.tabla.selection()
        self.tabla.delete(*self.tabla.get_children())
        for clave,c in self.grafo.conexiones.items():
            iid = '-'.join(clave)
            self.tabla.insert('', 'end', iid=iid, values=(iid,f'{c.distancia:g}','Bloqueada' if c.bloqueada else 'Disponible'),tags=('cerrada',) if c.bloqueada else ())
        if seleccion and self.tabla.exists(seleccion[0]):
            self.tabla.selection_set(seleccion[0])

    def _clave(self):
        """Devuelve la clave ``(origen, destino)`` de la conexión seleccionada.

        Lanza ``ValueError`` si el usuario aún no ha seleccionado una fila en la tabla.
        """
        seleccion = self.tabla.selection()
        if not seleccion:
            raise ValueError('Seleccione una conexión de la tabla.')
        return tuple(seleccion[0].split('-'))

    def _seleccionar(self, evento=None):
        """Carga en el campo de entrada la distancia actual de la conexión elegida."""
        try: self.peso.set(f'{self.grafo.conexiones[self._clave()].distancia:g}')
        except ValueError: pass

    def alternar(self):
        """Bloquea o habilita la conexión seleccionada y recalcula la ruta mínima."""
        try:
            clave = self._clave()
            self.grafo.bloquear(clave, not self.grafo.conexiones[clave].bloqueada)
            self._actualizar_tabla(); self.calcular()
        except ValueError as e: messagebox.showwarning('Conexión',str(e),parent=self)

    def editar(self):
        """Actualiza la distancia en metros de la conexión seleccionada y recalcula."""
        try:
            self.grafo.cambiar_distancia(self._clave(),self.peso.get().strip().replace(',','.'))
            self._actualizar_tabla(); self.calcular()
        except ValueError as e: messagebox.showerror('Distancia inválida',str(e),parent=self)

    def restaurar(self):
        """Restablece el grafo original desde ``crear_grafo`` y actualiza la vista."""
        self.grafo = crear_grafo(); self._actualizar_tabla(); self._seleccionar(); self.calcular()

    def calcular(self):
        """Ejecuta Dijkstra entre origen y destino y actualiza los resultados y el mapa.

        Si existe camino habilitado, presenta la distancia total en metros, el
        recorrido por códigos (``A → B → ...``) y el detalle con nombres completos
        y nodos evaluados. Si no hay ruta posible o los extremos no son válidos,
        informa el estado correspondiente y redibuja el grafo.
        """
        try:
            self.resultado = self.algoritmo.calcular(self.grafo,self.nombres.get(self.origen.get()),self.nombres.get(self.destino.get()))
        except ValueError as e:
            self.resultado = None; self.distancia.set('—'); self.estado.set(str(e)); self.detalle.set(''); self.dibujar(); return
        r = self.resultado
        if r.ruta:
            self.distancia.set(f'{r.distancia:g} m')
            self.estado.set(' → '.join(r.ruta))
            self.detalle.set(' → '.join(self.grafo.ubicaciones[n].nombre for n in r.ruta) + f'\n{len(r.ruta)} ubicaciones en la ruta · {len(r.visitados)} nodos evaluados')
        else:
            self.distancia.set('Sin ruta'); self.estado.set('No existe un recorrido habilitado.'); self.detalle.set('Habilite conexiones o seleccione otros extremos.')
        self.dibujar()

    def dibujar(self):
        """Dibuja en el ``Canvas`` la red completa y resalta la ruta calculada.

        Escala las coordenadas esquemáticas ``(x, y)`` de cada ubicación al tamaño
        actual del lienzo, pinta cada conexión según su estado (disponible,
        ruta mínima o bloqueada), añade etiquetas clicables con los metros y
        representa las ubicaciones destacando en verde las incluidas en la ruta.
        """
        cv = self.canvas; cv.delete('all')
        w,h = max(cv.winfo_width(),500),max(cv.winfo_height(),300)
        margen_x,margen_y = 74,50

        # Conversión de la cuadrícula esquemática (0..3, 0..2) a píxeles del lienzo.
        pos = {n:(margen_x+u.x*(w-2*margen_x)/3,margen_y+u.y*(h-2*margen_y-15)/2) for n,u in self.grafo.ubicaciones.items()}

        # Conjunto normalizado de aristas que forman parte de la ruta mínima actual.
        ruta = self.resultado.ruta if self.resultado else ()
        aristas = {tuple(sorted((a,b))) for a,b in zip(ruta,ruta[1:])}

        # Dibujo de conexiones (línea, etiqueta de metros, fondo blanco y evento de clic).
        for clave,c in self.grafo.conexiones.items():
            x1,y1=pos[c.origen]; x2,y2=pos[c.destino]
            color = RED if c.bloqueada else GREEN if clave in aristas else '#a4b3c2'
            linea = cv.create_line(x1,y1,x2,y2,fill=color,width=5 if clave in aristas else 2,dash=(7,5) if c.bloqueada else (),tags=('arista',))
            mx,my=(x1+x2)/2,(y1+y2)/2
            texto = cv.create_text(mx+(13 if x1==x2 else 0),my-(10 if y1==y2 else 0),text=f'{c.distancia:g} m',fill=color if clave in aristas or c.bloqueada else MUTED,font=('Segoe UI',9,'bold'))
            fondo=cv.create_rectangle(*cv.bbox(texto),fill='white',outline=''); cv.tag_lower(fondo,texto)
            for item in (linea,texto,fondo):
                cv.tag_bind(item,'<Button-1>',lambda e,k=clave:self._clic_arista(k))

        # Dibujo de ubicaciones (círculo, código interno y nombre debajo del nodo).
        for n,(x,y) in pos.items():
            color=GREEN if n in ruta else BLUE
            cv.create_oval(x-17,y-17,x+17,y+17,fill=color,outline='white',width=2)
            cv.create_text(x,y,text=n,fill='white',font=('Segoe UI',11,'bold'))
            cv.create_text(x,y+28,text=self.grafo.ubicaciones[n].nombre,fill=INK,font=('Segoe UI',9,'bold'))

    def _clic_arista(self,clave):
        """Selecciona en la tabla la conexión pulsada en el mapa y carga su peso."""
        iid='-'.join(clave); self.tabla.selection_set(iid); self.tabla.see(iid); self._seleccionar()
