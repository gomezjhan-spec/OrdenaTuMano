"""Mesa gráfica, controles y reproducción de las trazas del algoritmo."""
import tkinter as tk
from tkinter import messagebox, ttk
from threading import Thread
from queue import Queue, Empty
from math import sin, pi
from juego import Juego
from cartas import nombre_carta, elegir_descarte
from sonidos import reproducir, detener
from visuales import redondeado, dibujar_carta, dibujar_mesa, medidas_cartas

BG, PANEL, MESA = "#0e1718", "#172627", "#123c31"
ORO, TEXTO, SUAVE, MARFIL = "#d8bc83", "#f5f3e9", "#a6b8b3", "#faf7ed"


class Aplicacion(tk.Tk):
    """Aplicación de escritorio con navegación y animación no bloqueante."""

    def __init__(self):
        super().__init__()
        self.title("Ordena tu mano | Laboratorio de algoritmos")
        # Mantener toda la aplicación dentro del área de pantalla disponible.
        ancho = min(1240, self.winfo_screenwidth()-40)
        alto = min(820, self.winfo_screenheight()-100)
        self.geometry(f"{ancho}x{alto}")
        self.minsize(min(940, ancho), min(600, alto))
        self.configure(bg=BG)
        self.sonido = tk.BooleanVar(value=True)
        self.animar = tk.BooleanVar(value=True)
        self.velocidad = tk.IntVar(value=150)
        self.volumen = tk.IntVar(value=65)
        self.transicion = None
        self.hover = None
        self.fotograma = None
        self.parcial = None
        self.generacion = 0
        self.ocupado = False
        self.juego = None
        self.privacidad = False
        self.menu()

    def limpiar(self):
        """Invalida animaciones pendientes al navegar."""
        self.generacion += 1
        self.ocupado = False
        self.transicion = self.hover = self.parcial = self.fotograma = None
        self.privacidad = False
        detener()
        for widget in self.winfo_children():
            widget.destroy()

    def texto(self, padre, texto, tam=12, color=TEXTO, fondo=BG, negrita=False):
        return tk.Label(padre, text=texto, bg=fondo, fg=color,
                        font=("Segoe UI", tam, "bold" if negrita else "normal"))

    def boton(self, padre, texto, accion, principal=False):
        fondo = ORO if principal else "#233a38"
        hover = "#ecd39c" if principal else "#36534e"
        def ejecutar():
            self.audio("clic")
            accion()
        boton = tk.Button(padre, text=texto, command=ejecutar, relief="flat", bd=0,
                         bg=fondo, fg=BG if principal else TEXTO,
                         activebackground=hover, activeforeground=BG if principal else TEXTO,
                         disabledforeground="#788680", cursor="hand2",
                         font=("Segoe UI", 11, "bold"), padx=18, pady=10)
        boton.bind("<Enter>", lambda _: boton.config(bg=hover) if str(boton["state"]) != "disabled" else None)
        boton.bind("<Leave>", lambda _: boton.config(bg=fondo))
        return boton

    def audio(self, nombre):
        if self.sonido.get():
            reproducir(nombre, self.volumen.get())

    def alternar_sonido(self):
        if not self.sonido.get():
            detener()
        else:
            self.audio("clic")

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
            dibujar_mesa(visual, w, h)
            visual.create_text(w/2, h*.15, text="EL ARTE DE ORDENAR", fill=ORO,
                               font=("Segoe UI", 11, "bold"))
            ancho = min(115, (w-100)/3, h*.35/1.5)
            alto = ancho*1.5
            for i, valor in enumerate(("5", "6", "7")):
                x = w/2+(i-1)*(ancho+12)-ancho/2
                y = h*.48-alto/2+abs(i-1)*22
                dibujar_carta(visual, x, y, ancho, alto, ("♥", int(valor)), ORO)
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
            ("01   Jugar contra la CPU", self.nueva_partida, True),
            ("02   Dos jugadores locales", lambda: self.nueva_partida(True), False),
            ("03   Laboratorio experimental", self.laboratorio, False),
            ("04   Cómo jugar", self.instrucciones, False),
            ("05   Salir", self.destroy, False)]:
            boton = self.boton(grupo, nombre, accion, destacado)
            boton.config(anchor="w")
            boton.pack(fill="x", pady=4)
        self.texto(self, "INSERTION SORT + SELECTION SORT", 10, SUAVE).pack(side="bottom", pady=18)

    def dialogo(self, titulo, subtitulo, contenido, acciones=()):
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
        if acciones:
            controles = tk.Frame(marco, bg=BG)
            controles.pack(fill="x", pady=(24, 0))
            def elegir(accion):
                ventana.destroy()
                accion()
            for i, (nombre, accion) in enumerate(acciones):
                self.boton(controles, nombre, lambda a=accion: elegir(a), i == 0).pack(side="left", expand=True, fill="x", padx=3)
        else:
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
            ("03 / Algoritmos", "Jugador 1 usa inserción incremental; la CPU o Jugador 2 usa Selection Sort. En modo local, las manos se ocultan al pasar el turno. Cada intercambio cuenta como un movimiento."),
            ("04 / Resultado", "Gana quien complete ambas combinaciones al finalizar su turno. Si el mazo se agota sin ganador, hay empate.")
        ])

    def nueva_partida(self, local=False):
        self.limpiar()
        self.juego = Juego(visualizar=True, local=local)
        self.privacidad = local and not self.juego.terminada
        barra = tk.Frame(self, bg=BG)
        barra.pack(fill="x", padx=24, pady=12)
        self.texto(barra, "ORDENA TU MANO", 19, ORO, negrita=True).pack(side="left")
        self.boton(barra, "Menú", self.menu).pack(side="right")
        self.boton(barra, "Reiniciar", lambda: self.nueva_partida(self.juego.local)).pack(side="right", padx=6)
        for nombre, variable in [("Sonido", self.sonido), ("Animación", self.animar)]:
            tk.Checkbutton(barra, text=nombre, variable=variable, bg=BG, fg=TEXTO,
                           selectcolor=PANEL, activebackground=BG, activeforeground=TEXTO,
                           command=self.alternar_sonido if nombre == "Sonido" else None).pack(side="right")
        cuerpo = tk.Frame(self, bg=BG)
        cuerpo.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        lateral = tk.Frame(cuerpo, bg=PANEL, width=260)
        lateral.pack(side="right", fill="y", padx=(12, 0))
        lateral.pack_propagate(False)
        self.texto(lateral, "ANÁLISIS EN VIVO", 12, ORO, PANEL, True).pack(pady=(10, 5))
        self.metricas = []
        for nombre, subtitulo in (("INSERTION SORT", self.juego.nombre("humano").upper()), ("SELECTION SORT", self.juego.nombre("cpu").upper())):
            panel = tk.Frame(lateral, bg="#203533", padx=10, pady=5)
            panel.pack(fill="x", padx=10, pady=3)
            self.texto(panel, subtitulo, 9, SUAVE, "#203533").pack(anchor="w")
            self.texto(panel, nombre, 10, ORO, "#203533", True).pack(anchor="w")
            numero = self.texto(panel, "0", 20, TEXTO, "#203533", True)
            numero.pack(anchor="w")
            detalle = self.texto(panel, "comparaciones · 0 intercambios", 9, SUAVE, "#203533")
            detalle.pack(anchor="w")
            self.metricas.append((numero, detalle))
        self.combos = self.texto(lateral, "", 11, ORO, PANEL)
        self.combos.pack(pady=5)
        self.texto(lateral, "Velocidad de animación", 9, SUAVE, PANEL).pack()
        tk.Scale(lateral, from_=30, to=300, variable=self.velocidad, orient="horizontal",
                 bg=PANEL, fg=TEXTO, highlightthickness=0, troughcolor=MESA,
                 showvalue=False).pack(fill="x", padx=20)
        self.texto(lateral, "Volumen", 9, SUAVE, PANEL).pack()
        tk.Scale(lateral, from_=0, to=100, variable=self.volumen, orient="horizontal",
                 bg=PANEL, fg=TEXTO, highlightthickness=0, troughcolor=MESA,
                 showvalue=False).pack(fill="x", padx=24)
        acciones = tk.Frame(lateral, bg=PANEL)
        acciones.pack(pady=4)
        self.boton(acciones, "Pista", self.pista).pack(side="left", padx=3)
        self.boton(acciones, "Reglas", self.instrucciones).pack(side="left", padx=3)
        self.registro = self.texto(lateral, "", 10, SUAVE, PANEL)
        self.registro.config(wraplength=230, justify="left")
        self.registro.pack(pady=4, padx=12)
        zona = tk.Frame(cuerpo, bg=MESA)
        zona.pack(side="left", fill="both", expand=True)
        self.lienzo = tk.Canvas(zona, bg=MESA, highlightthickness=0)
        zona.grid_rowconfigure(0, weight=1)
        zona.grid_columnconfigure(0, weight=1)
        self.lienzo.grid(row=0, column=0, sticky="nsew")
        self.lienzo.bind("<Configure>", lambda _: self.dibujar())
        self.lienzo.bind("<Button-1>", self.clic)
        self.lienzo.bind("<Motion>", self.mover_cursor)
        self.lienzo.bind("<Leave>", self.salir_cursor)
        controles = tk.Frame(zona, bg=MESA)
        controles.grid(row=1, column=0, sticky="ew", pady=(5, 3))
        self.boton_mazo = self.boton(controles, "Robar del mazo", lambda: self.robar("mazo"), True)
        self.boton_mazo.pack(side="left", padx=12)
        self.boton_descarte = self.boton(controles, "Robar del descarte", lambda: self.robar("descarte"))
        self.boton_descarte.pack(side="left")
        self.boton_revelar = self.boton(controles, "Mostrar mi mano", self.revelar, True)
        if local:
            self.boton_revelar.pack(side="right", padx=8)
        self.mensaje = self.texto(zona, "", 10, TEXTO, MESA)
        self.mensaje.grid(row=2, column=0, sticky="ew", pady=(2, 9))
        self.zonas = []
        self.zonas_robo = []
        self.fotograma = None
        self.seleccion = None
        self.actualizar()
        if self.juego.terminada:
            self.after(0, self.resultado)

    def carta(self, x, y, ancho, alto, carta=None, borde="#d6d6cb"):
        dibujar_carta(self.lienzo, x, y, ancho, alto, carta, borde)

    def dibujar(self):
        """Distribuye tres filas completas sin recortar naipes ni controles."""
        if not self.juego or not hasattr(self, "lienzo"):
            return
        c, j = self.lienzo, self.juego
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 200 or h < 200:
            self.zonas = []
            self.zonas_robo = []
            return
        dibujar_mesa(c, w, h)
        ancho, alto, separacion = medidas_cartas(w, h)
        paso = ancho + separacion

        def fila(cartas, y, resaltar=(), lado=""):
            inicio = (w-len(cartas)*paso+separacion)/2
            zonas = []
            posiciones = []
            for i, carta in enumerate(cartas):
                x, yy = inicio+i*paso, y
                if self.transicion and self.transicion[0] == lado:
                    _, a, b, t = self.transicion
                    if i in (a, b):
                        otro = b if i == a else a
                        x += (otro-i)*paso*(1-t)
                        yy += (-1 if i == a else 1)*8*sin(pi*t)
                hover = lado == j.activo and i == self.hover and not self.ocupado and not self.privacidad
                if hover:
                    yy -= 7
                borde = ORO if i in resaltar or hover else "#c8d2bd"
                posiciones.append((i, x, yy, carta, borde, hover))
                # Área de interacción estable: no cambia al elevar la carta.
                base_x = inicio+i*paso
                zonas.append((base_x, y-7, base_x+ancho, y+alto))
            # Elevar y dibujar al final la carta activa, sin alterar los índices.
            for i, x, yy, carta, borde, hover in posiciones:
                if not hover:
                    self.carta(x, yy, ancho, alto, carta, borde)
            for i, x, yy, carta, borde, hover in posiciones:
                if hover:
                    self.carta(x, yy, ancho, alto, carta, borde)
            return zonas

        activo = j.activo
        contrario = "cpu" if activo == "humano" else "humano"
        mano_opuesta = j.mano_cpu if contrario == "cpu" else j.mano_humano
        anim_opuesta = self.fotograma and self.fotograma[0] == contrario
        anim_activa = self.fotograma and self.fotograma[0] == activo
        y_cpu = 42
        y_mano = h-alto-24
        centro = (y_cpu+y_mano)/2
        algoritmo = "Selection Sort" if contrario == "cpu" else "Insertion Sort"
        c.create_text(w/2,25,text=f"{j.nombre(contrario).upper()}  /  {algoritmo.upper()}",
                      fill=SUAVE,font=("Segoe UI",10,"bold"))
        cartas_opuestas = self.fotograma[1] if anim_opuesta else mano_opuesta if j.terminada else [None]*len(mano_opuesta)
        fila(cartas_opuestas,y_cpu,self.fotograma[2] if anim_opuesta else (),contrario)
        x1, x2 = w/2-ancho-27, w/2+27
        if j.mazo:
            for dx, dy in ((-4, 4), (-2, 2)):
                redondeado(c, x1+dx, centro+dy, x1+ancho+dx, centro+alto+dy, 7,
                           fill="#203e34", outline="#a18f6d")
            self.carta(x1, centro, ancho, alto)
        else:
            redondeado(c, x1, centro, x1+ancho, centro+alto, 7, fill="", outline="#6a8b79")
        if j.descarte:
            self.carta(x2, centro, ancho, alto, j.descarte[-1])
        else:
            redondeado(c, x2, centro, x2+ancho, centro+alto, 7, fill="", outline="#6a8b79", dash=(4,4))
        c.create_text(x1+ancho/2, centro+alto+12, text=f"MAZO · {len(j.mazo)}",
                      fill=SUAVE, font=("Segoe UI", 9, "bold"))
        c.create_text(x2+ancho/2, centro+alto+12, text="DESCARTE",
                      fill=SUAVE, font=("Segoe UI", 9, "bold"))
        self.zonas_robo = [(x1, centro, x1+ancho, centro+alto, "mazo"),
                           (x2, centro, x2+ancho, centro+alto, "descarte")]
        mano = self.fotograma[1] if anim_activa else j.mano_activa
        estado = j.combinaciones_humano()
        marcas = self.fotograma[2] if anim_activa else estado["indices_escalera"]+estado["indices_trio"]
        if self.seleccion is not None and not anim_activa:
            marcas = marcas+(self.seleccion,)
        if self.privacidad:
            mano, marcas = [None]*len(mano), ()
        algoritmo = "INSERTION SORT" if activo == "humano" else "SELECTION SORT"
        c.create_text(w/2,y_mano-16,text=f"{j.nombre(activo).upper()}  /  {algoritmo}",
                      fill=TEXTO,font=("Segoe UI",10,"bold"))
        self.zonas = fila(mano,y_mano,marcas,activo)

    def actualizar(self, parcial=None):
        j = self.juego
        a, b = j.cont_humano, j.cont_cpu
        habilitado = not self.ocupado and not self.privacidad and j.fase == "robar"
        self.boton_revelar.config(state="normal" if self.privacidad else "disabled")
        self.boton_mazo.config(state="normal" if habilitado and j.mazo else "disabled")
        self.boton_descarte.config(state="normal" if habilitado and j.descarte else "disabled")
        for lado, total, ultimo, widgets in (
            ("humano", a, j.ultimo_humano, self.metricas[0]),
            ("cpu", b, j.ultimo_cpu, self.metricas[1])):
            valores = total
            if self.parcial and self.parcial[0] == lado:
                valores = {k: total[k]-ultimo[k]+self.parcial[1][k] for k in total}
            widgets[0].config(text=f"{valores['comparaciones']:,}")
            widgets[1].config(text=f"Total: {valores['movimientos']:,} intercambios\nÚltimo robo: {ultimo['comparaciones']} comp. / {ultimo['movimientos']} mov.")
        estado = j.combinaciones_humano()
        self.combos.config(text="COMBINACIONES\n" + ("✓" if estado["escalera"] else "○") +
                           " Escalera   " + ("✓" if estado["trio"] else "○") + " Trío")
        if self.privacidad:
            self.combos.config(text="MANO OCULTA")
        self.registro.config(text=j.historial[-1])
        mensajes = {"robar": "Roba una carta para comenzar tu turno.",
                    "descartar": "Selecciona una carta de tu mano para descartarla.",
                    "cpu": "La computadora está jugando.",
                    "fin": f"Resultado: {j.ganador}"}
        texto = f"Entrega el equipo a {j.nombre(j.activo)} y pulsa Mostrar mi mano." if self.privacidad else parcial or f"Ronda {j.turno} · {j.nombre(j.activo)} · {mensajes[j.fase]}"
        self.mensaje.config(text=texto)
        self.dibujar()

    def revelar(self):
        """Confirma el cambio de participante sin mostrar la mano anterior."""
        self.privacidad = False
        self.actualizar()

    def robar(self, origen):
        if self.privacidad or self.ocupado or self.juego.fase != "robar":
            return
        try:
            self.juego.robar_humano(origen)
        except ValueError as error:
            messagebox.showwarning("Robo", str(error))
            return
        self.audio("robo")
        lado = self.juego.activo
        self.reproducir_traza(lado, getattr(self.juego,"traza_"+lado), self.actualizar)

    def reproducir_traza(self, lado, traza, fin):
        """Interpola los intercambios reales sin alterar los contadores."""
        token = self.generacion
        self.ocupado = True
        self.hover = None
        def valido():
            return token == self.generacion
        def terminar():
            self.fotograma = self.transicion = self.parcial = None
            self.ocupado = False
            fin()
        def paso(i):
            if not valido():
                return
            if i >= len(traza) or not self.animar.get():
                terminar()
                return
            mano, cont, evento, a, b = traza[i]
            self.fotograma = (lado, mano, (a, b))
            self.parcial = (lado, cont)
            mensaje = f"{evento.capitalize()} · {cont['comparaciones']} comparaciones · {cont['movimientos']} intercambios"
            duracion = self.velocidad.get()
            if evento != "intercambio":
                self.actualizar(mensaje)
                self.after(duracion, lambda: paso(i+1))
                return
            self.audio("intercambio")
            cuadros = max(3, duracion//18)
            def deslizar(k):
                if not valido():
                    return
                if not self.animar.get():
                    terminar()
                    return
                t = k/cuadros
                suave = t*t*(3-2*t)
                self.transicion = (lado, a, b, suave)
                if k == 0:
                    self.actualizar(mensaje)
                else:
                    self.dibujar()
                if k == cuadros:
                    self.transicion = None
                    self.after(25, lambda: paso(i+1))
                else:
                    self.after(max(10, duracion//cuadros), lambda: deslizar(k+1))
            deslizar(0)
        paso(0)

    def mover_cursor(self, evento):
        indice = None
        if not self.ocupado and not self.privacidad and self.juego.fase == "descartar":
            indice = next((i for i, (x, y, x2, y2) in enumerate(self.zonas)
                           if x <= evento.x <= x2 and y <= evento.y <= y2), None)
        robo = not self.ocupado and not self.privacidad and self.juego.fase == "robar" and any(
            x <= evento.x <= x2 and y <= evento.y <= y2
            for x, y, x2, y2, _ in self.zonas_robo)
        self.lienzo.config(cursor="hand2" if indice is not None or robo else "")
        if self.hover != indice:
            self.hover = indice
            self.dibujar()

    def salir_cursor(self, _):
        if self.hover is not None:
            self.hover = None
            self.dibujar()

    def clic(self, evento):
        if self.ocupado or self.privacidad:
            return
        if self.juego.fase == "robar":
            for x, y, x2, y2, origen in self.zonas_robo:
                if x <= evento.x <= x2 and y <= evento.y <= y2:
                    self.robar(origen)
                    return
        if self.juego.fase != "descartar":
            return
        for i, (x, y, x2, y2) in enumerate(getattr(self, "zonas", [])):
            if x <= evento.x <= x2 and y <= evento.y <= y2:
                self.juego.descartar_humano(i)
                self.seleccion = self.hover = None
                self.audio("descarte")
                if self.juego.local and not self.juego.terminada:
                    self.privacidad = True
                self.actualizar()
                if self.juego.terminada:
                    self.resultado()
                elif not self.juego.local:
                    self.ocupado = True
                    token = self.generacion
                    self.after(450, lambda: self.cpu() if token == self.generacion else None)
                return

    def pista(self):
        if not self.ocupado and not self.privacidad and self.juego.fase == "descartar":
            self.seleccion = elegir_descarte(self.juego.mano_activa)
            self.actualizar("Sugerencia: " + nombre_carta(self.juego.mano_activa[self.seleccion]))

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
        self.audio("victoria" if j.ganador != "Empate" and j.ganador != "Computadora" else "final")
        r = j.resumen()
        titulo = "Partida empatada" if j.ganador == "Empate" else f"¡Victoria: {j.ganador}!"
        def detalle(lado):
            d = r[lado]
            return f"{d['comparaciones']:,} comparaciones · {d['movimientos']:,} intercambios"
        self.dialogo(titulo, "RESULTADOS DE LA PARTIDA", [
            ("Rondas jugadas", str(j.turno)),
            (j.nombre("humano") + " / Insertion Sort", detalle("humano")),
            (j.nombre("cpu") + " / Selection Sort", detalle("computadora")),
            ("Conclusión", "Insertar una carta aprovecha la mano previamente ordenada. Selection Sort revisa toda la mano.")
        ], (("Jugar otra vez", lambda: self.nueva_partida(j.local)), ("Menú", self.menu)))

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
