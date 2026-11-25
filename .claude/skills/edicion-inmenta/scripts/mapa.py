"""Mapa de cuadros del video (mismo que la voz de edicion-heras) y config.sh de la carpeta T.
Cada cuadro de salida n (t = n/30) sale del crudo en a + (t - o) de su pieza de salida/cortes.txt, más el arranque del
audio del crudo (el audio del .mov empieza ~38 ms después que el video). Así video y voz salen del mismo mapa (memoria
video-y-voz-mismo-mapa). Deja T/trabajo/mapa_cuadros.json {"mapa", "cortes", "arranque_audio", "fps_crudo"} y
T/config.sh (N, NH, GIRO, CRUDO, MAPA; CORTES_IA y MESA se completan en el paso de la IA). "pos" es la posición sin
redondear (cuadros_reales.py la usa si el crudo no es de 30 cps).
python mapa.py <V> <T>"""
import json, re, subprocess, sys
from pathlib import Path

V, T = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
FPS = 30
txt = (V / "salida/cortes.txt").read_text()
P = [tuple(float(x) for x in m.groups()) for m in re.finditer(r"^\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)", txt, re.M)]
tot = float(re.search(r"total\s+([\d.]+)", txt).group(1))
crudo = (V / "crudo/crudo.mov").resolve()
def probe(sel, campos):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", campos, "-of", "json", str(crudo)],
                          capture_output=True, text=True, check=True).stdout
a = json.loads(probe("a:0", "stream=start_time"))["streams"][0]
arr = float(a.get("start_time", 0) or 0)
v = json.loads(probe("v:0", "stream=width,height,r_frame_rate,nb_frames:stream_side_data=rotation"))["streams"][0]
n_, d_ = map(int, v["r_frame_rate"].split("/")); fps_src = n_ / d_
rot = next((int(s.get("rotation", 0)) for s in v.get("side_data_list", []) if "rotation" in s), 0)
w, h = v["width"], v["height"]
# ffmpeg ya gira solo según la rotación del archivo; GIRO es para crudos grabados de costado sin esa marca (el de Persona
# se ve acostado: transpose=1). Si el cuadro sale de costado en cuadros_reales.py, cambiar GIRO en config.sh.
if abs(rot) in (90, 270): w, h = h, w
giro = "transpose=1" if w > h else ""
if giro: w, h = h, w
NH = int(round(h * 1080 / w / 2) * 2)
N = round(tot * FPS)
mapa, pos, cortes = [], [], []
for n in range(N):
    t = n / FPS
    i = max(k for k, p in enumerate(P) if p[0] <= t + 1e-9)
    o, a0, b0 = P[i]
    if not cortes or cortes[-1][1] != i: cortes.append((n, i))
    c = (a0 + (t - o) + arr) * fps_src
    pos.append(round(max(0.0, c), 4)); mapa.append(max(0, round(c)))
assert all(mapa[i] <= mapa[i + 1] for i in range(N - 1)), "el mapa tiene que ir hacia adelante"
json.dump({"mapa": mapa, "pos": pos, "cortes": [n for n, _ in cortes], "arranque_audio": arr, "fps_crudo": fps_src},
          open(T / "trabajo/mapa_cuadros.json", "w"))
cfg = T / "config.sh"
viejo = cfg.read_text() if cfg.exists() else ""
extra = "".join(l + "\n" for l in viejo.splitlines() if l.startswith(("export CORTES_IA", "export MESA", "export SUBIR")))
if "CORTES_IA" not in extra: extra += 'export CORTES_IA=""   # paso 5: primer cuadro de cada tramo de la IA después del primero (el 06: "336")\n'
if "MESA" not in extra: extra += '# export MESA="1540,1588"   # paso 7: y de salida del borde de arriba de la mesa de la IA, uno por tramo\n'
cfg.write_text(f'export T="{T}" N={N} NH={NH} GIRO="{giro}" CRUDO="{crudo}" MAPA="{T}/trabajo/mapa_cuadros.json"\n' + extra)
print(f"{N} cuadros ({tot:.2f} s), {len(cortes)} piezas, crudo {w}x{h} a {fps_src:.3f} cps -> 1080x{NH}, giro '{giro}', "
      f"arranque del audio {arr * 1000:.1f} ms")
if NH < 1350: print(f"AVISO: el crudo queda de 1080x{NH} (horizontal o cuadrado): la persona al 60 % no llena el cuadro de la IA. Avisarle.")
