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
        self.texto(self, "UNIVERSIDAD DEL VALLE    /    GRUPO 01", 11, SUAVE).pack(pady=(36, 5))
        self.texto(self, "♠  ♥  ♣  ♦", 42, ORO).pack(pady=15)
        self.texto(self, "Ordena tu mano", 43, negrita=True).pack()
        self.texto(self, "Un duelo de cartas. Dos estrategias de ordenamiento.", 15, SUAVE).pack(pady=14)
        for nombre, accion, destacado in [
            ("Nueva partida", self.nueva_partida, True),
            ("Laboratorio experimental", self.laboratorio, False),
            ("Cómo jugar", self.instrucciones, False),
            ("Salir", self.destroy, False)]:
            self.boton(self, nombre, accion, destacado).pack(pady=5, ipadx=55)
        self.texto(self, "INSERTION SORT  /  SELECTION SORT", 10, ORO).pack(side="bottom", pady=25)

    def instrucciones(self):
        messagebox.showinfo("Reglas", "Forma cuatro cartas consecutivas del mismo palo y tres del mismo valor, sin compartir cartas.\n\nRoba del mazo o del descarte y elige una carta de tu mano para descartarla. El as vale 1.\n\nTu mano se mantiene ordenada por inserción; la CPU usa selección. Los contadores registran comparaciones e intercambios. Gana quien complete ambas combinaciones al finalizar su turno; si el mazo se agota, hay empate.")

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
        controles = tk.Frame(zona, bg=MESA)
        controles.pack(fill="x", pady=12)
        self.boton(controles, "Robar del mazo", lambda: self.robar("mazo"), True).pack(side="left", padx=12)
        self.boton(controles, "Robar del descarte", lambda: self.robar("descarte")).pack(side="left")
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
        self.texto(self, "Laboratorio experimental", 30, negrita=True).pack(pady=25)
        self.texto(self, "100 · 1.000 · 5.000 · 10.000 elementos", 14, SUAVE).pack()
        self.texto(self, "Entradas ordenadas, inversas y aleatorias", 12, SUAVE).pack(pady=5)
        estado = self.texto(self, "Listo para medir.", 12, ORO)
        estado.pack(pady=15)
        progreso = ttk.Progressbar(self, maximum=24, length=500)
        progreso.pack(pady=10)
        salida = tk.Text(self, height=17, width=95, bg=PANEL, fg=TEXTO, font=("Consolas", 10))
        salida.pack(padx=20, pady=10)
        cola = Queue()
        token = self.generacion
        def trabajo():
            try:
                from laboratorio import ejecutar
                ejecutar(progreso=lambda fila: cola.put(("fila", fila)))
                cola.put(("fin", "Archivos generados en resultados/."))
            except Exception as error:
                cola.put(("error", str(error)))
        def iniciar():
            iniciar_boton.config(state="disabled")
            Thread(target=trabajo, daemon=True).start()
            consultar()
        def consultar():
            if token != self.generacion:
                return
            try:
                while True:
                    tipo, valor = cola.get_nowait()
                    if tipo == "fila":
                        progreso.step()
                        salida.insert("end", str(valor)+"\n")
                        salida.see("end")
                    else:
                        estado.config(text=valor)
                        iniciar_boton.config(state="normal")
                        return
            except Empty:
                self.after(120, consultar)
        iniciar_boton = self.boton(self, "Ejecutar experimentos", iniciar, True)
        iniciar_boton.pack(pady=5)
        self.boton(self, "Volver al menú", self.menu).pack(pady=5)


def iniciar():
    """Abre la aplicación."""
    Aplicacion().mainloop()
