# Hoja de control de las ráfagas (12 cuadros por fila; claves en rojo).
# Uso: python -I hoja_control.py <proyecto> [salida.jpg] [por_rafaga|todas] [R1 ...]
#      salida por defecto: <proyecto>/control/hoja_broll.jpg
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan as PL  # noqa: E402

P = PL.proyecto()
PLN = PL.cargar(P)
B = str(P / "broll")
args = [a for a in sys.argv[2:]]
OUT = args.pop(0) if args and args[0].endswith((".jpg", ".png")) else str(P / "control" / "hoja_broll.jpg")
modo = args.pop(0) if args and args[0] in ("por_rafaga", "todas") else "por_rafaga"
RAF = {k: v[0] for k, v in PL.tiempos(PLN).items()}
sel = args or list(RAF)
js = json.load(open(os.path.join(B, "rafagas.json")))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
TW, TH, C = 270, 203, 12
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
fb = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
filas = []
for r in sel:
    ents = js.get(r, [])
    t0 = round(RAF[r] * 30)
    marcas, fr = [], t0
    for e in ents:
        marcas.append((fr, e))
        fr += e["cuadros"]
    if modo == "por_rafaga" and len(marcas) > C:
        claves = [m for m in marcas if m[1]["clave"]]
        resto = [m for m in marcas if not m[1]["clave"] and m[1].get("tipo") != "flash"]
        paso = max(1, len(resto) // max(1, C - len(claves)))
        elegidas = sorted(claves + resto[::paso][: C - len(claves)], key=lambda m: m[0])
        marcas = elegidas
    for i in range(0, len(marcas), C):
        filas.append((r, marcas[i:i + C]))
hoja = Image.new("RGB", (TW * C, TH * len(filas)), "black")
d = ImageDraw.Draw(hoja)
for j, (r, ms) in enumerate(filas):
    for i, (fr, e) in enumerate(ms):
        t = Image.open(os.path.join(B, e["archivo"])).convert("RGB").resize((TW, TH))
        hoja.paste(t, (i * TW, j * TH))
        txt = "%s %.2fs %dc %s" % (r, fr / 30, e["cuadros"], e.get("tipo", ""))
        d.rectangle([i * TW, j * TH, i * TW + 8 * len(txt) + 4, j * TH + 18], fill="yellow")
        d.text((i * TW + 2, j * TH + 1), txt, fill="black", font=f)
        if e["clave"]:
            d.text((i * TW + 8, j * TH + TH - 30), e["palabra"].upper(), fill=(255, 60, 60), font=fb,
                   stroke_width=2, stroke_fill="black")
hoja.save(OUT, quality=82)
print(OUT, hoja.size)
