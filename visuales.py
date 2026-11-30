"""Naipes ilustrados de dominio público y geometría de la mesa."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw

ARCHIVO = Path(__file__).resolve().parent / "assets" / "cartas" / "baraja.png"
FILAS = {"♣": 0, "♦": 1, "♥": 2, "♠": 3}


def medidas_cartas(ancho, alto):
    """Calcula un tamaño proporcional para ocho cartas y tres filas."""
    separacion = 8
    w = max(12, min(94, int((ancho-48-7*separacion)/8), int((alto-125)/4.5)))
    return w, round(w*1.5), separacion


def redondeado(c, x, y, x2, y2, r=8, **opciones):
    """Rectángulo suavizado con curvas cuadráticas."""
    r = min(r, (x2-x)/2, (y2-y)/2)
    puntos = (x+r,y, x2-r,y, x2,y, x2,y+r, x2,y2-r, x2,y2,
              x2-r,y2, x+r,y2, x,y2, x,y2-r, x,y+r, x,y)
    return c.create_polygon(*puntos, smooth=True, splinesteps=16, **opciones)


def dibujar_mesa(c, w, h):
    """Fieltro oscuro, marco fino y profundidad visual."""
    c.create_rectangle(0, 0, w, h, fill="#102c25", outline="")
    for i in range(8):
        m = 4+i*3
        color = f"#{16+i:02x}{47+i*2:02x}{39+i:02x}"
        redondeado(c,m,m,w-m,h-m,18,fill=color,outline="")
    redondeado(c, 12, 12, w-12, h-12, 16, fill="", outline="#3e6352", width=1)
    c.create_oval(w*.16, h*.16, w*.84, h*.84, outline="#335a49")
    c.create_text(w/2, h/2, text="♠", fill="#34594a", font=("Segoe UI Symbol", 56))


@lru_cache(maxsize=1)
def _baraja():
    """Carga una sola vez la lámina original de 56 posiciones."""
    with Image.open(ARCHIVO) as imagen:
        return imagen.convert("RGBA")


@lru_cache(maxsize=54)
def imagen_original(carta):
    """Extrae un naipe sin compartir píxeles con el siguiente."""
    if carta is None:
        fila, columna = 3, 13
    else:
        palo, valor = carta
        if not 1 <= valor <= 13:
            raise ValueError("Valor de carta inválido")
        fila, columna = FILAS[palo], valor-1
    baraja = _baraja()
    w, h = baraja.size
    limites = (round(columna*w/14), round(fila*h/4),
               round((columna+1)*w/14), round((fila+1)*h/4))
    return baraja.crop(limites)


@lru_cache(maxsize=240)
def imagen_carta(carta, ancho, alto):
    """Escala conservando proporciones y añade esquinas antialias."""
    original = imagen_original(carta)
    # El recurso original mide 75 x 112/113; usar el mismo aspecto.
    imagen = original.resize((ancho, alto), Image.Resampling.LANCZOS)
    if carta is None:
        # Cambiar el azul intenso del dorso a verde oscuro de la mesa.
        pixeles = []
        for r,g,b,a in imagen.getdata():
            if b > r*1.25 and b > g*1.15:
                pixeles.append((int(18+r*.22),int(48+g*.4),int(39+b*.19),a))
            else:
                pixeles.append((r,g,b,a))
        imagen.putdata(pixeles)
    escala = 3
    mascara = Image.new("L", (ancho*escala,alto*escala), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0,0,ancho*escala-1,alto*escala-1),
        radius=max(2,round(ancho*.07*escala)),fill=255)
    mascara = mascara.resize((ancho,alto), Image.Resampling.LANCZOS)
    from PIL import ImageChops
    imagen.putalpha(ImageChops.multiply(imagen.getchannel("A"),mascara))
    return imagen


def dibujar_carta(c, x, y, w, h, carta=None, borde="#c8d2bd"):
    """Dibuja el naipe completo como imagen; conserva referencias de Tk."""
    from PIL import ImageTk
    w, h = max(1,round(w)), max(1,round(h))
    r = max(2,w*.07)
    redondeado(c,x+2,y+4,x+w+2,y+h+4,r,fill="#0b211b",outline="")
    redondeado(c,x-1,y-1,x+w+1,y+h+1,r,
               fill=borde,outline=borde,width=1)
    if getattr(c, "_tam_naipes", None) != (w,h):
        c._tam_naipes = (w,h)
        c._fotos_naipes = {}
    if carta not in c._fotos_naipes:
        c._fotos_naipes[carta] = ImageTk.PhotoImage(imagen_carta(carta,w,h),master=c)
    c.create_image(x,y,image=c._fotos_naipes[carta],anchor="nw")
