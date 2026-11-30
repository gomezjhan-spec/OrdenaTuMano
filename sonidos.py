"""Efectos originales sintetizados localmente, sin archivos externos."""
import math
import struct
import wave
from pathlib import Path
from tempfile import gettempdir

TONOS = {"robo": (440, 660), "descarte": (330, 220),
         "victoria": (523, 659, 784, 1047), "cpu": (294, 392),
         "comparacion": (700,), "intercambio": (500,)}


def reproducir(nombre):
    """Reproduce WAV asíncrono en Windows; no interrumpe el juego."""
    try:
        import winsound
        ruta = Path(gettempdir()) / f"ordena_mano_v1_{nombre}.wav"
        if not ruta.exists():
            muestras = bytearray()
            for frecuencia in TONOS[nombre]:
                for i in range(2205):
                    envolvente = min(1, i / 100, (2205-i) / 400)
                    valor = int(5500 * envolvente * math.sin(2*math.pi*frecuencia*i/22050))
                    muestras.extend(struct.pack("<h", valor))
            with wave.open(str(ruta), "wb") as audio:
                audio.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
                audio.writeframes(muestras)
        winsound.PlaySound(str(ruta), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (ImportError, OSError, RuntimeError):
        pass
