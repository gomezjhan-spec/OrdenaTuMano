"""Audio original sintetizado: papel, madera y acordes suaves."""
import math
import random
import struct
import wave
from pathlib import Path
from tempfile import gettempdir

TASA = 22050
EFECTOS = {
    "clic": (0.065, (660,), .03),
    "robo": (0.19, (330, 495), .72),
    "descarte": (0.15, (196, 294), .50),
    "intercambio": (0.09, (440, 587), .16),
    "cpu": (0.24, (220, 330, 440), .10),
    "victoria": (0.85, (523.25, 659.25, 783.99, 1046.50), .02),
    "final": (0.55, (392, 330, 262), .02),
}


def sintetizar(nombre, volumen=65):
    """Devuelve PCM de 16 bits con envolvente, armónicos y textura de papel."""
    duracion, notas, ruido = EFECTOS[nombre]
    rng = random.Random(42)
    ganancia = min(100, max(0, int(volumen)))/100
    salida = bytearray()
    previo = 0.0
    for i in range(int(TASA*duracion)):
        t = i/TASA
        total = 0.0
        for j, f in enumerate(notas):
            inicio = j*duracion*.16
            edad = t-inicio
            if edad >= 0:
                envolvente = min(1, edad/.012)*math.exp(-edad/(duracion*.30))
                tono = math.sin(2*math.pi*f*edad)+.22*math.sin(4*math.pi*f*edad)
                total += tono*envolvente/len(notas)
        blanco = rng.uniform(-1,1)
        textura = (blanco-previo)*ruido*.35*math.exp(-t/(duracion*.28))
        previo = blanco
        fundido = min(1, t/.006, (duracion-t)/.025)
        valor = int(12000*ganancia*fundido*(total+textura))
        salida.extend(struct.pack("<h", max(-32768,min(32767,valor))))
    return bytes(salida)


def reproducir(nombre, volumen=65):
    """Reproduce un WAV asíncrono en Windows, con caché por volumen."""
    if volumen <= 0 or nombre not in EFECTOS:
        return
    try:
        import winsound
        nivel = min(100, max(0, int(volumen)//5*5))
        ruta = Path(gettempdir()) / f"ordena_mano_v3_{nombre}_{nivel}.wav"
        if not ruta.exists():
            with wave.open(str(ruta), "wb") as audio:
                audio.setparams((1,2,TASA,0,"NONE","not compressed"))
                audio.writeframes(sintetizar(nombre,nivel))
        winsound.PlaySound(str(ruta), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (ImportError, OSError, RuntimeError):
        pass


def detener():
    """Silencia inmediatamente cualquier efecto activo."""
    try:
        import winsound
        winsound.PlaySound(None, 0)
    except (ImportError, OSError, RuntimeError):
        pass
