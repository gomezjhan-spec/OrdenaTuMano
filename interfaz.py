"""Mesa gráfica, controles y reproducción de las trazas del algoritmo."""
import tkinter as tk
from tkinter import messagebox, ttk
from threading import Thread
from queue import Queue, Empty
from pathlib import Path
from juego import Juego
from cartas import FIGURAS, nombre_carta, elegir_descarte
from sonidos import reproducir

BG, PANEL, MESA = "#10191a", "#1b2828", "#173d32"
ORO, TEXTO, SUAVE, MARFIL = "#d8bc83", "#f5f3e9", "#a6b8b3", "#faf7ed"


class Aplicacion(tk.Tk):
    """Aplicación de escritorio con navegación y animación no bloqueante."""

    def __init__(self):
        super().__init__()
        self.title("Ordena tu mano | Laboratorio de algoritmos")
        self.geometry("1200x780")
        self.minsize(990, 680)
        self.configure(bg=BG)
        self.sonido = tk.BooleanVar(value=True)
        self.animar = tk.BooleanVar(value=True)
        self.velocidad = tk.IntVar(value=130)
        self.generacion = 0
        self.ocupado = False
        self.juego = None
        self.menu()

    def limpiar(self):
        """Invalida animaciones pendientes al navegar."""
        self.generacion += 1
        self.ocupado = False
        for widget in self.winfo_children():
            widget.destroy()

    def texto(self, padre, texto, tam=12, color=TEXTO, fondo=BG, negrita=False):
        return tk.Label(padre, text=texto, bg=fondo, fg=color,
                        font=("Segoe UI", tam, "bold" if negrita else "normal"))

    def boton(self, padre, texto, accion, principal=False):
        return tk.Button(padre, text=texto, command=accion, relief="flat", bd=0,
                         bg=ORO if principal else PANEL, fg=BG if principal else TEXTO,
                         activebackground="#809d8b", activeforeground=BG,
                         cursor="hand2", font=("Segoe UI", 11, "bold"), padx=18, pady=10)

    def audio(self, nombre):
        if self.sonido.get():
            reproducir(nombre)

    def menu(self):
        self.limpiar()
        barra = tk.Frame(self, bg=BG)
        barra.pack(fill="x", padx=36, pady=22)
        self.texto(barra, "ORDENA / 01", 12, ORO, negrita=True).pack(side="left")
        self.texto(barra, "UNIVERSIDAD DEL VALLE   ·   GRUPO 01", 10, SUAVE).pack(side="right")
        tk.Frame(self, bg="#354743", height=1).pack(fill="x", padx=36)
        centro = tk.Frame(self, bg=BG)
        centro.pack(expand=True, fill="both", padx=36, pady=30)
        visual = tk.Canvas(centro, bg=MESA, highlightthickness=0, width=400)
        visual.pack(side="left", expand=True, fill="both")
        def portada(evento):
            w, h = evento.width, evento.height
            visual.delete("all")
            visual.create_rectangle(18, 18, w-18, h-18, outline="#45695b", width=2)
            visual.create_rectangle(27, 27, w-27, h-27, outline="#355b4d")
            visual.create_text(w/2, h*.15, text="EL ARTE DE ORDENAR", fill=ORO,
                               font=("Segoe UI", 11, "bold"))
            ancho = min(104, (w-100)/3)
            alto = ancho*1.45
            for i, valor in enumerate(("5", "6", "7")):
                x = w/2+(i-1)*(ancho+12)-ancho/2
                y = h*.48-alto/2+abs(i-1)*22
                visual.create_rectangle(x+5, y+7, x+ancho+5, y+alto+7, fill="#0c2721", outline="")
                visual.create_rectangle(x, y, x+ancho, y+alto, fill=MARFIL, outline=ORO, width=2)
                visual.create_text(x+10, y+10, anchor="nw", text=valor+"♥", fill="#ad3446", font=("Segoe UI Symbol", 14, "bold"))
                visual.create_text(x+ancho/2, y+alto/2, text="♥", fill="#ad3446", font=("Segoe UI Symbol", 35))
            visual.create_text(w/2, h*.82, text="52 CARTAS   /   2 ALGORITMOS", fill=SUAVE,
                               font=("Segoe UI", 10, "bold"))
        visual.bind("<Configure>", portada)
        contenido = tk.Frame(centro, bg=BG, width=390)
        contenido.pack(side="right", fill="y", padx=(28, 8))
        contenido.pack_propagate(False)
        grupo = tk.Frame(contenido, bg=BG)
        grupo.place(relx=.5, rely=.5, anchor="center", relwidth=1)
        self.texto(grupo, "PROYECTO 01    /    ESCALERA DE MANO", 10, ORO).pack(anchor="w")
        self.texto(grupo, "Ordena tu mano", 30, negrita=True).pack(anchor="w", pady=(8, 4))
        subtitulo = self.texto(grupo, "Un duelo de cartas. Dos estrategias de ordenamiento.", 13, SUAVE)
        subtitulo.config(wraplength=360, justify="left")
        subtitulo.pack(anchor="w", pady=(0, 23))
        for nombre, accion, destacado in [
            ("01   Nueva partida", self.nueva_partida, True),
            ("02   Laboratorio experimental", self.laboratorio, False),
            ("03   Cómo jugar", self.instrucciones, False),
            ("04   Salir", self.destroy, False)]:
            boton = self.boton(grupo, nombre, accion, destacado)
            boton.config(anchor="w")
            boton.pack(fill="x", pady=4)
        self.texto(self, "INSERTION SORT + SELECTION SORT", 10, SUAVE).pack(side="bottom", pady=18)

    def dialogo(self, titulo, subtitulo, contenido):
        """Modal con la identidad visual del juego."""
        ventana = tk.Toplevel(self)
        ventana.title(titulo)
        ventana.configure(bg=BG)
        ventana.resizable(False, False)
        ventana.transient(self)
        marco = tk.Frame(ventana, bg=BG, padx=28, pady=24)
        marco.pack(fill="both", expand=True)
        self.texto(marco, subtitulo, 10, ORO, negrita=True).pack(anchor="w")
        self.texto(marco, titulo, 24, negrita=True).pack(anchor="w", pady=(6, 20))
        for encabezado, detalle in contenido:
            self.texto(marco, encabezado, 12, ORO, negrita=True).pack(anchor="w", pady=(8, 3))
            etiqueta = self.texto(marco, detalle, 11, SUAVE)
            etiqueta.config(wraplength=440, justify="left")
            etiqueta.pack(anchor="w")
        self.boton(marco, "Entendido", ventana.destroy, True).pack(fill="x", pady=(24, 0))
        ventana.update_idletasks()
        x = self.winfo_rootx()+(self.winfo_width()-ventana.winfo_width())//2
        y = self.winfo_rooty()+(self.winfo_height()-ventana.winfo_height())//2
        ventana.geometry(f"+{max(0,x)}+{max(0,y)}")
        ventana.bind("<Escape>", lambda _: ventana.destroy())
        ventana.grab_set()

    def instrucciones(self):
        self.dialogo("Cómo jugar", "GUÍA DE LA PARTIDA", [
            ("01 / Objetivo", "Forma cuatro cartas consecutivas del mismo palo y un trío del mismo valor, sin compartir cartas. El as vale 1."),
            ("02 / Tu turno", "Roba del mazo o del descarte. Selecciona una carta de tu mano para volver a tener siete."),
            ("03 / Algoritmos", "Tu mano usa inserción incremental; la CPU usa Selection Sort. Cada intercambio cuenta como un movimiento."),
            ("04 / Resultado", "Gana quien complete ambas combinaciones al finalizar su turno. Si el mazo se agota sin ganador, hay empate.")
        ])

    def nueva_partida(self):
        self.limpiar()
        self.juego = Juego(visualizar=True)
        barra = tk.Frame(self, bg=BG)
        barra.pack(fill="x", padx=24, pady=12)
        self.texto(barra, "ORDENA TU MANO", 19, ORO, negrita=True).pack(side="left")
        self.boton(barra, "Menú", self.menu).pack(side="right")
        self.boton(barra, "Reiniciar", self.nueva_partida).pack(side="right", padx=6)
        for nombre, variable in [("Sonido", self.sonido), ("Animación", self.animar)]:
            tk.Checkbutton(barra, text=nombre, variable=variable, bg=BG, fg=TEXTO,
                           selectcolor=PANEL, activebackground=BG, activeforeground=TEXTO).pack(side="right")
        cuerpo = tk.Frame(self, bg=BG)
        cuerpo.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        lateral = tk.Frame(cuerpo, bg=PANEL, width=260)
        lateral.pack(side="right", fill="y", padx=(12, 0))
        lateral.pack_propagate(False)
        self.texto(lateral, "RENDIMIENTO", 14, ORO, PANEL, True).pack(pady=20)
        self.metricas = self.texto(lateral, "", 12, TEXTO, PANEL)
        self.metricas.pack(padx=10)
        self.combos = self.texto(lateral, "", 12, ORO, PANEL)
        self.combos.pack(pady=24)
        self.texto(lateral, "Velocidad de animación (ms)", 10, SUAVE, PANEL).pack()
        tk.Scale(lateral, from_=30, to=300, variable=self.velocidad, orient="horizontal",
                 bg=PANEL, fg=TEXTO, highlightthickness=0, troughcolor=MESA).pack(fill="x", padx=20)
        self.boton(lateral, "Sugerir descarte", self.pista).pack(pady=15)
        self.boton(lateral, "Reglas", self.instrucciones).pack()
        self.registro = self.texto(lateral, "", 10, SUAVE, PANEL)
        self.registro.config(wraplength=230, justify="left")
        self.registro.pack(pady=20, padx=12)
        zona = tk.Frame(cuerpo, bg=MESA)
        zona.pack(side="left", fill="both", expand=True)
        self.lienzo = tk.Canvas(zona, bg=MESA, highlightthickness=0)
        self.lienzo.pack(fill="both", expand=True)
        self.lienzo.bind("<Configure>", lambda _: self.dibujar())
        self.lienzo.bind("<Button-1>", self.clic)
        self.lienzo.bind("<Motion>", self.mover_cursor)
        controles = tk.Frame(zona, bg=MESA)
        controles.pack(fill="x", pady=12)
        self.boton_mazo = self.boton(controles, "Robar del mazo", lambda: self.robar("mazo"), True)
        self.boton_mazo.pack(side="left", padx=12)
        self.boton_descarte = self.boton(controles, "Robar del descarte", lambda: self.robar("descarte"))
        self.boton_descarte.pack(side="left")
        self.mensaje = self.texto(zona, "", 12, TEXTO, MESA)
        self.mensaje.pack(pady=(0, 12))
        self.fotograma = None
        self.seleccion = None
        self.actualizar()

    def carta(self, x, y, ancho, alto, carta=None, borde="#d6d6cb"):
        c = self.lienzo
        c.create_rectangle(x+3, y+5, x+ancho+3, y+alto+5, fill="#0d2b24", outline="")
        c.create_rectangle(x, y, x+ancho, y+alto, fill=MARFIL if carta else "#28494a",
                           outline=borde, width=3)
        if carta is None:
            c.create_rectangle(x+6, y+6, x+ancho-6, y+alto-6, outline=ORO)
            c.create_text(x+ancho/2, y+alto/2, text="◆", font=("Segoe UI Symbol", 25), fill=ORO)
            return
        palo, valor = carta
        color = "#ad3446" if palo in ("♥", "♦") else "#172729"
        letra = str(FIGURAS.get(valor, valor))
        c.create_text(x+9, y+8, text=letra+palo, anchor="nw",
                      fill=color, font=("Segoe UI Symbol", 13, "bold"))
        c.create_text(x+ancho/2, y+alto/2, text=palo, fill=color, font=("Segoe UI Symbol", 33))
        c.create_text(x+ancho-8, y+alto-8, text=letra+palo, anchor="se",
                      fill=color, font=("Segoe UI Symbol", 12, "bold"))

    def dibujar(self):
        if not self.juego or not hasattr(self, "lienzo"):
            return
        c, j = self.lienzo, self.juego
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 100 or h < 200:
            return
        c.create_rectangle(12, 12, w-12, h-12, outline="#426454", width=2)
        ancho = min(75, (w-100)/8-7)
        alto = ancho*1.4
        def fila(cartas, y, resaltar=()):
            inicio = (w-len(cartas)*(ancho+9)+9)/2
            for i, carta in enumerate(cartas):
                x = inicio+i*(ancho+9)
                self.carta(x, y, ancho, alto, carta, ORO if i in resaltar else "#d6d6cb")
            return inicio
        cpu = self.fotograma and self.fotograma[0] == "cpu"
        humano = self.fotograma and self.fotograma[0] == "humano"
        c.create_text(w/2, 30, text="COMPUTADORA  /  SELECTION SORT", fill=SUAVE, font=("Segoe UI", 11, "bold"))
        fila(self.fotograma[1] if cpu else j.mano_cpu if j.terminada else [None]*len(j.mano_cpu),
             49, self.fotograma[2] if cpu else ())
        centro = h/2-alto/2-10
        self.carta(w/2-ancho-22, centro, ancho, alto)
        self.carta(w/2+22, centro, ancho, alto, j.descarte[-1] if j.descarte else None)
        c.create_text(w/2-ancho/2-22, centro+alto+15, text=f"MAZO · {len(j.mazo)}", fill=SUAVE)
        c.create_text(w/2+ancho/2+22, centro+alto+15, text="DESCARTE", fill=SUAVE)
        mano = self.fotograma[1] if humano else j.mano_humano
        estado = j.combinaciones_humano()
        marcas = self.fotograma[2] if humano else estado["indices_escalera"]+estado["indices_trio"]
        if self.seleccion is not None and not humano:
            marcas = marcas+(self.seleccion,)
        y = h-alto-35
        c.create_text(w/2, y-18, text="TU MANO  /  INSERTION SORT", fill=TEXTO, font=("Segoe UI", 11, "bold"))
        x = fila(mano, y, marcas)
        self.zonas = [(x+i*(ancho+9), y, x+i*(ancho+9)+ancho, y+alto) for i in range(len(mano))]

    def actualizar(self, parcial=None):
        j = self.juego
        a, b = j.cont_humano, j.cont_cpu
        habilitado = not self.ocupado and j.fase == "robar"
        self.boton_mazo.config(state="normal" if habilitado and j.mazo else "disabled")
        self.boton_descarte.config(state="normal" if habilitado and j.descarte else "disabled")
        self.metricas.config(text=f"INSERTION SORT\n{a['comparaciones']:,} comparaciones\n{a['movimientos']:,} intercambios\n\nSELECTION SORT\n{b['comparaciones']:,} comparaciones\n{b['movimientos']:,} intercambios")
        estado = j.combinaciones_humano()
        self.combos.config(text="COMBINACIONES\n\n" + ("✓" if estado["escalera"] else "○") +
                           " Escalera\n" + ("✓" if estado["trio"] else "○") + " Trío")
        self.registro.config(text="ACTIVIDAD\n\n" + "\n\n".join(j.historial[-3:]))
        mensajes = {"robar": "Roba una carta para comenzar tu turno.",
                    "descartar": "Selecciona una carta de tu mano para descartarla.",
                    "cpu": "La computadora está jugando.",
                    "fin": f"Resultado: {j.ganador}"}
        self.mensaje.config(text=parcial or f"Ronda {j.turno} · {mensajes[j.fase]}")
        self.dibujar()

    def robar(self, origen):
        if self.ocupado or self.juego.fase != "robar":
            return
        try:
            self.juego.robar_humano(origen)
        except ValueError as error:
            messagebox.showwarning("Robo", str(error))
            return
        self.audio("robo")
        self.reproducir_traza("humano", self.juego.traza_humano, self.actualizar)

    def reproducir_traza(self, lado, traza, fin):
        token = self.generacion
        self.ocupado = True
        def paso(i):
            if token != self.generacion:
                return
            if i >= len(traza) or not self.animar.get():
                self.fotograma = None
                self.ocupado = False
                fin()
                return
            mano, cont, evento, a, b = traza[i]
            self.fotograma = (lado, mano, (a, b))
            self.actualizar(f"{evento.capitalize()} · {cont['comparaciones']} comparaciones · {cont['movimientos']} intercambios")
            self.after(self.velocidad.get(), lambda: paso(i+1))
        paso(0)

    def mover_cursor(self, evento):
        habilitado = not self.ocupado and self.juego.fase == "descartar"
        dentro = any(x <= evento.x <= x2 and y <= evento.y <= y2
                     for x, y, x2, y2 in getattr(self, "zonas", []))
        self.lienzo.config(cursor="hand2" if habilitado and dentro else "")

    def clic(self, evento):
        if self.ocupado or self.juego.fase != "descartar":
            return
        for i, (x, y, x2, y2) in enumerate(getattr(self, "zonas", [])):
            if x <= evento.x <= x2 and y <= evento.y <= y2:
                self.juego.descartar_humano(i)
                self.seleccion = None
                self.audio("descarte")
                self.actualizar()
                if self.juego.terminada:
                    self.resultado()
                else:
                    self.ocupado = True
                    token = self.generacion
                    self.after(450, lambda: self.cpu() if token == self.generacion else None)
                return

    def pista(self):
        if not self.ocupado and self.juego.fase == "descartar":
            self.seleccion = elegir_descarte(self.juego.mano_humano)
            self.actualizar("Sugerencia: " + nombre_carta(self.juego.mano_humano[self.seleccion]))

    def cpu(self):
        self.juego.jugar_cpu()
        self.audio("cpu")
        self.reproducir_traza("cpu", self.juego.traza_cpu, self.despues_cpu)

    def despues_cpu(self):
        self.actualizar()
        if self.juego.terminada:
            self.resultado()

    def resultado(self):
        j = self.juego
        if j.ganador == "Humano":
            self.audio("victoria")
        r = j.resumen()
        messagebox.showinfo("Partida finalizada",
                            f"{j.ganador}\nRondas: {j.turno}\n\n"
                            f"Humano: {r['humano']['comparaciones']} comparaciones\n"
                            f"CPU: {r['computadora']['comparaciones']} comparaciones")

    def laboratorio(self):
        self.limpiar()
        barra = tk.Frame(self, bg=BG)
        barra.pack(fill="x", padx=30, pady=16)
        self.texto(barra, "LABORATORIO / 02", 12, ORO, negrita=True).pack(side="left")
        volver = self.boton(barra, "Volver al menú", self.menu)
        volver.pack(side="right")
        self.texto(self, "Rendimiento de los algoritmos", 28, negrita=True).pack(pady=(5, 4))
        self.texto(self, "4 tamaños   ·   3 escenarios   ·   2 algoritmos", 12, SUAVE).pack(pady=(0, 15))
        estado = self.texto(self, "Listo para ejecutar 24 mediciones.", 12, ORO)
        estado.pack()
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure("Lab.Horizontal.TProgressbar", troughcolor=PANEL, background=ORO)
        progreso = ttk.Progressbar(self, maximum=24, length=500, style="Lab.Horizontal.TProgressbar")
        progreso.pack(pady=10)
        contenedor = tk.Frame(self, bg=BG)
        contenedor.pack(fill="both", expand=True, padx=30, pady=8)
        columnas = ("n", "escenario", "algoritmo", "comparaciones", "movimientos", "segundos")
        estilo.configure("Lab.Treeview", background=PANEL, fieldbackground=PANEL,
                         foreground=TEXTO, rowheight=28, borderwidth=0, font=("Segoe UI", 10))
        estilo.configure("Lab.Treeview.Heading", background="#2c4140", foreground=ORO, font=("Segoe UI", 10, "bold"))
        tabla = ttk.Treeview(contenedor, columns=columnas, show="headings", style="Lab.Treeview")
        for clave, titulo, ancho in zip(columnas, ("Tamaño", "Escenario", "Algoritmo", "Comparaciones", "Intercambios", "Segundos"), (75, 115, 150, 130, 130, 100)):
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho, anchor="center")
        scroll = ttk.Scrollbar(contenedor, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        tabla.pack(fill="both", expand=True)
        cola = Queue()
        token = self.generacion
        botones = tk.Frame(self, bg=BG)
        botones.pack(pady=(4, 20))
        def abrir_resultados():
            import os
            from laboratorio import SALIDA
            if hasattr(os, "startfile") and SALIDA.exists():
                os.startfile(str(SALIDA))
            else:
                messagebox.showinfo("Resultados", str(SALIDA))
        def trabajo():
            try:
                from laboratorio import ejecutar
                ejecutar(progreso=lambda fila: cola.put(("fila", fila)))
                cola.put(("fin", "24 mediciones completas · CSV y 3 gráficas generados."))
            except Exception as error:
                cola.put(("error", str(error)))
        def iniciar():
            tabla.delete(*tabla.get_children())
            progreso["value"] = 0
            estado.config(text="Midiendo algoritmos...")
            iniciar_boton.config(state="disabled")
            volver.config(state="disabled")
            resultados.config(state="disabled")
            Thread(target=trabajo, daemon=True).start()
            consultar()
        def consultar():
            if token != self.generacion:
                return
            try:
                while True:
                    tipo, valor = cola.get_nowait()
                    if tipo == "fila":
                        progreso["value"] = progreso["value"]+1
                        fila = tabla.insert("", "end", values=(valor["n"], valor["escenario"],
                            valor["algoritmo"].replace("_", " ").title(),
                            f'{valor["comparaciones"]:,}', f'{valor["movimientos"]:,}', f'{valor["segundos"]:.6f}'))
                        tabla.see(fila)
                        estado.config(text=f'{int(progreso["value"])} de 24 mediciones')
                    else:
                        estado.config(text=valor)
                        iniciar_boton.config(state="normal")
                        volver.config(state="normal")
                        resultados.config(state="normal" if tipo == "fin" else "disabled")
                        return
            except Empty:
                self.after(120, consultar)
        iniciar_boton = self.boton(botones, "Ejecutar experimentos", iniciar, True)
        iniciar_boton.pack(side="left", padx=6)
        resultados = self.boton(botones, "Abrir resultados", abrir_resultados)
        resultados.config(state="disabled")
        resultados.pack(side="left", padx=6)


def iniciar():
    """Abre la aplicación."""
    Aplicacion().mainloop()
