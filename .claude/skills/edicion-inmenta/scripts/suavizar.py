"""v5: suaviza en el tiempo las máscaras de Vision, que tiemblan de un cuadro al otro aunque la persona esté quieta
(en el contorno cambian 18 de 255 por cuadro y el borde de Persona parpadeaba 2,2 veces más que el crudo).

Cada máscara se promedia con las de los 2 cuadros de antes y de después, pero cada vecino pesa según cuánto se parece
la imagen en ese punto: donde la imagen no cambió (el borde quieto, el pelo) se promedia y deja de temblar; donde hubo
movimiento real (una mano que pasa, un corte del crudo) el vecino no cuenta y la máscara sigue al cuadro.
python suavizar.py <carpeta_mascaras> <carpeta_guia_jpg> <salida>"""
import sys
from collections import deque
from pathlib import Path
import cv2, numpy as np

R, SIG_T, SIG_C = 2, 1.2, 8.0          # cuadros a cada lado, caída en el tiempo, diferencia de gris tolerada (0-255)

def guia(p, forma):
    g = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    if g.shape != forma: g = cv2.resize(g, (forma[1], forma[0]), interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(g.astype(np.float32), (0, 0), 1.5)

def main(mas, gui, sal):
    mas, gui, sal = Path(mas), Path(gui), Path(sal); sal.mkdir(parents=True, exist_ok=True)
    nombres = sorted(p.stem for p in mas.glob("*.png"))
    forma = cv2.imread(str(mas / f"{nombres[0]}.png"), cv2.IMREAD_GRAYSCALE).shape
    def carga(i):
        return (cv2.imread(str(mas / f"{nombres[i]}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32), guia(gui / f"{nombres[i]}.jpg", forma))
    ventana = deque(); siguiente = 0
    for i in range(len(nombres)):
        while siguiente < len(nombres) and siguiente <= i + R:
            ventana.append((siguiente, *carga(siguiente))); siguiente += 1
        while ventana[0][0] < i - R:
            ventana.popleft()
        _, _, g0 = next(v for v in ventana if v[0] == i)
        num = np.zeros(forma, np.float32); den = np.zeros(forma, np.float32)
        for k, m, g in ventana:
            w = np.exp(-0.5 * ((k - i) / SIG_T) ** 2) * np.exp(-((g - g0) / SIG_C) ** 2)
            num += w * m; den += w
        cv2.imwrite(str(sal / f"{nombres[i]}.png"), np.clip(num / den + 0.5, 0, 255).astype(np.uint8))
    print(sal.name, len(nombres), "máscaras")

if __name__ == "__main__":
    main(*sys.argv[1:4])
