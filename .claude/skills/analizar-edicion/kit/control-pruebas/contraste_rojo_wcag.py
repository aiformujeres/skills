"""Contraste (WCAG) de la palabra roja contra el fondo que la rodea, en los planos con palabra roja."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation
TR = Path(__file__).parent / "_trabajo"
def lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def L(rgb):
    r = lin(rgb.astype(float))
    return 0.2126 * r[..., 0] + 0.7152 * r[..., 1] + 0.0722 * r[..., 2]
res = []
for n in ["p00", "p01", "p04", "p05", "p06", "p11", "p13", "p16", "p19", "p26", "p28", "p30", "p32"]:
    im = np.asarray(Image.open(TR / f"{n}.png").convert("RGB")).astype(int)
    zona = im[270:1248, 65:1015]
    R, G, B = zona[..., 0], zona[..., 1], zona[..., 2]
    rojo = (R > 120) & (R > 2.2 * G) & (R > 2.2 * B) & (G < 60)
    if rojo.sum() < 2000:
        res.append(f"{n}: sin palabra roja grande ({rojo.sum()} px)")
        continue
    anillo = binary_dilation(rojo, iterations=14) & ~binary_dilation(rojo, iterations=4)
    lt, lf = np.median(L(zona[rojo])), np.median(L(zona[anillo]))
    cr = (max(lt, lf) + 0.05) / (min(lt, lf) + 0.05)
    fondo = np.median(zona[anillo], axis=0).astype(int)
    res.append(f"{n}: palabra roja {rojo.sum()} px | fondo alrededor RGB {tuple(fondo)} | contraste {cr:.2f}:1")
txt = "\n".join(res)
print(txt)
(Path(__file__).parent / "medidas_contraste.txt").write_text(txt + "\n(WCAG: 3:1 es el mínimo para letra grande; rojo #C1000F sobre negro da ~3,3:1)\n")
