"""Paso 5: las fuentes de los tramos para FLUX 3 Video Edit: la persona recortada al 60 % (cara en y ~900) sobre una
pared crema lisa con degradé, subida SUBIR px para dejar lugar abajo a la mesa. Una fuente por tramo de la IA
(CORTES_IA en config.sh). Cada tramo lleva video antes que después se descarta (la IA tarda en acomodarse al arrancar):
el primero 1,5 s (sus primeros 45 cuadros al revés), los demás 1 s (los 30 cuadros anteriores). interpolar.py saltea
lo mismo. Deja ia/tramo_<A, B...>_fuente.mp4 con la voz.
source "$T/config.sh" && python tramos.py"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from comun import T, NH, W, H, RW, RH, OX, OY, TRAMOS, PUBLIC, E

NAT, MAS = PUBLIC / E("NAT", "nat"), T / "trabajo" / E("MAS", "mascaras_t")
VOZ = T / "trabajo/voz.wav"
y = np.linspace(0, 1, H)[:, None, None]
PARED = Image.fromarray(np.broadcast_to((np.array([214, 206, 194]) * (1 - 0.18 * y)).astype(np.uint8), (H, W, 3)).copy())
_mic = T / "ia/mic_fijo.png"
MIC = np.asarray(Image.open(_mic).convert("L"), np.float32) / 255 if _mic.exists() else np.zeros((NH, W), np.float32)

def cuadro(n):
    im = Image.open(NAT / f"{n + 1:04d}.jpg").convert("RGB")
    a = np.asarray(Image.open(MAS / f"{n + 1:04d}.png").convert("L"), np.float32) / 255
    a = np.maximum(np.clip((a - 0.2) / 0.65, 0, 1), MIC)
    al = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    c = PARED.copy(); c.paste(im.resize((RW, RH), Image.LANCZOS), (OX, OY), al.resize((RW, RH), Image.LANCZOS))
    return c

def tramo(cuadros, audio_desde, salida):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-ss", str(max(0, audio_desde)), "-t", str(len(cuadros) / 30), "-i", str(VOZ), "-map", "0:v", "-map", "1:a",
                          "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(salida)], stdin=subprocess.PIPE)
    for n in cuadros:
        p.stdin.write(np.asarray(cuadro(n), np.uint8).tobytes())
    p.stdin.close(); p.wait()

for i, (L, (a, b)) in enumerate(TRAMOS.items()):
    antes = list(range(44, -1, -1)) if i == 0 else list(range(a - 30, a))
    tramo(antes + list(range(a, b)), 0 if i == 0 else (a - 30) / 30, T / f"ia/tramo_{L}_fuente.mp4")
    print(f"tramo {L}: cuadros {a}-{b - 1} ({(b - a) / 30:.1f} s + {len(antes) / 30:.1f} s antes) -> ia/tramo_{L}_fuente.mp4")
