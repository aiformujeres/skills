#!/usr/bin/env python3
"""Completa el paquete de Premiere para que se vea y suene como el mp4 final. Solo lee trabajo/ y salida/.
Lo llama empaquetar.py (no hace falta correrlo a mano):
~/.local/share/demucs-venv/bin/python -B completar_paquete.py <xml del paquete, con pathurl ya en medios/> [n n n ...]
Agrega a medios/ y al .xml (que se reescribe en el paquete):
  "<CLIENTE> recortado ... .mov" (ProRes 4444 con alfa): la persona de la cámara con su máscara (render.mascara), solo
      en las filas de las fotos de arriba y solo en los tramos con foto arriba -> queda delante del clip, la chica y el racimo
  un PNG del tamaño del cuadro, transparente, por bloque de subtítulo (render.subtitulo, mismos tiempos que render.SUBS)
  audio: voz procesada (tmp/voz_mezcla.wav) y música con EQ y ducking (tmp/musica_mezcla.wav), apagadas
La referencia (mp4 final apagado) queda arriba de todo. Con números de cuadro al final arma además cuadros de control
(control_capas.jpg al lado del xml: mp4 | capas del paquete | diferencia x4)."""
import shutil, subprocess, sys, unicodedata, importlib.util
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

sys.dont_write_bytecode = True
if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help")):
    print(__doc__); sys.exit(0)
import numpy as np
from PIL import Image

import comun as K

AQUI = K.AQUI
spec = importlib.util.spec_from_file_location("armar_xml", AQUI / "armar_xml.py")
AX = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AX)
R, L = AX.R, AX.L
W, H, FPS, N, TPF, RATE = AX.W, AX.H, AX.FPS, AX.N, AX.TPF, AX.RATE
PAQ = K.PAQUETE
MED = PAQ / "medios"
XML = PAQ / f"{K.SECUENCIA}.xml"
MARCA = "recortado (va encima de las fotos de arriba)"
MANU = MED / f"{K.C.CLIENTE} {MARCA}.mov"
VOZP = MED / "Voz procesada (como el mp4).wav"
MUSP = MED / "Musica con ducking (como el mp4).wav"
FINAL = AX.FINAL


def url(p):
    return f"file://localhost{quote(str(p))}"


def archivo(fid, p, dur, video=True, audio=0):
    med = ""
    if video:
        med += (f"<video><samplecharacteristics>{RATE}<width>{W}</width><height>{H}</height><anamorphic>FALSE</anamorphic>"
                "<pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></video>")
    if audio:
        med += ("<audio><samplecharacteristics><depth>32</depth><samplerate>48000</samplerate></samplecharacteristics>"
                f"<channelcount>{audio}</channelcount></audio>")
    return (f'<file id="{fid}"><name>{escape(p.name)}</name><pathurl>{url(p)}</pathurl>{RATE}<duration>{dur}</duration>'
            f"<media>{med}</media></file>")


def ascii_(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return "".join(c for c in s if c.isalnum() or c in " -").strip()[:32]


# ---------------------------------------------------------------- tramos con algo arriba
def arriba(n):
    a = [e for e in R.visibles(n) if e["lugar"] in R.ARRIBA]
    return (min(e["caja"][1] for e in a), max(e["caja"][3] for e in a)) if a else None


FILAS = {n: arriba(n) for n in range(N)}
TRAMOS = []
for n in range(N):
    if FILAS[n]:
        if TRAMOS and TRAMOS[-1][1] == n:
            TRAMOS[-1][1] = n + 1
        else:
            TRAMOS.append([n, n + 1])
ABAJO_Y0 = min((e["caja"][1] for e in R.ENTRADAS if e["lugar"] not in R.ARRIBA), default=H)
assert max((f[1] for f in FILAS.values() if f), default=0) <= ABAJO_Y0, "el recorte de la persona pisaría fotos de abajo"
assert TRAMOS, "no hay nada arriba en todo el video: el .mov recortado no hace falta (sacar esa parte)"


def crudo(ultimo):
    """Cuadros de la cámara (rotados como el render), RGB con matriz BT.709 explícita."""
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(L.CRUDO), "-vf",
                          "scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    k, tam = 0, W * H * 3
    while k <= ultimo:
        b = p.stdout.read(tam)
        if len(b) < tam:
            break
        yield k, np.frombuffer(b, np.uint8).reshape(H, W, 3)
        k += 1
    p.terminate()


def manu(control):
    """ProRes 4444 con alfa, los tramos uno detrás de otro. Devuelve {n de control: cuadro base de cámara}."""
    ns = [n for a, b in TRAMOS for n in range(a, b)]
    nec = {}
    for n in ns:
        nec.setdefault(L.cuadro_camara(n), []).append(n)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                            "-r", K.FPS_STR, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le",
                            "-c:v", "prores_ks", "-profile:v", "4444", "-vendor", "apl0", "-alpha_bits", "16",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(MANU)],
                           stdin=subprocess.PIPE)
    bases, hechos = {}, 0
    for k, f in crudo(max(L.cuadro_camara(n) for n in set(ns) | set(control))):
        for n in [x for x in control if L.cuadro_camara(x) == k]:
            bases[n] = f.copy()
        for n in nec.get(k, []):
            y0, y1 = FILAS[n]
            m = np.zeros((H, W), np.float32)
            m[y0:y1] = R.mascara(k)[y0:y1]
            a = np.round(m * 255).astype(np.uint8)
            rgba = np.zeros((H, W, 4), np.uint8)
            rgba[..., :3] = f * (a[..., None] > 0)
            rgba[..., 3] = a
            enc.stdin.write(rgba.tobytes())
            hechos += 1
    enc.stdin.close(); enc.wait()
    assert hechos == len(ns), (hechos, len(ns))
    return bases


def subs():
    out = []
    for i, b in enumerate(R.SUBS):
        rgb, al = R.subtitulo(b["texto"])
        lienzo = np.zeros((H, W, 4), np.uint8)
        y = AX.R.P.SUB["base"] - 100
        lienzo[y:y + 140, :, :3] = np.round(rgb).astype(np.uint8)
        lienzo[y:y + 140, :, 3] = np.round(al[..., 0] * 255).astype(np.uint8)
        p = MED / f"sub {i + 1:03d} {b['a'] / FPS:05.2f}s {ascii_(b['texto'])}.png"
        Image.fromarray(lienzo).save(p, compress_level=3)
        out.append((b, p))
    return out


def xml(original, sub_pngs):
    s = Path(original).read_text(encoding="utf-8")
    assert MARCA not in s, "el xml de origen ya está completado"
    # la persona recortada (los tramos van seguidos en el .mov)
    items, pos = [], 0
    total = sum(b - a for a, b in TRAMOS)
    for i, (a, b) in enumerate(TRAMOS):
        f = archivo("filem-1", MANU, total) if i == 0 else '<file id="filem-1"/>'
        items.append(AX.clip(f"manu-{i + 1}", MANU.name, a, b, pos, pos + b - a, f))
        pos += b - a
    v_manu = AX.pista_v(items)
    # V9: subtítulos
    items = [AX.clip(f"sub-{i + 1}", p.name, b["a"], b["b"], 0, b["b"] - b["a"], archivo(f"files-{i + 1}", p, b["b"] - b["a"]))
             for i, (b, p) in enumerate(sub_pngs)]
    v_subs = AX.pista_v(items)
    i = s.find("</video><audio><format>")
    j = s.rfind("<track>", 0, i)                      # la pista de referencia (mp4 final) sigue arriba de todo
    s = s[:j] + v_manu + v_subs + s[j:]
    # A4 / A5: voz procesada y música con ducking, apagadas
    pistas = ""
    for n, (p, fid) in enumerate(((VOZP, "filea-1"), (MUSP, "filea-2"))):
        c = AX.clip(f"a{4 + n}-1", p.name, 0, N, 0, N, archivo(fid, p, AX.dur_f(p), False, 2), enabled=False, audio=True)
        pistas += AX.pista_a([c])
    k = s.rfind("</audio></media></sequence>")
    s = s[:k] + pistas + s[k:]
    XML.write_text(s, encoding="utf-8")


def control(ns, bases, sub_pngs, dest):
    """Cuadro armado con las capas del paquete (cámara, fotos de arriba como el render, la persona del .mov, fotos de abajo
    de medios/, subtítulo de medios/) contra el mp4 final."""
    pos, idx = 0, {}
    for a, b in TRAMOS:
        for n in range(a, b):
            idx[n] = pos; pos += 1
    capas_png = {}
    for p in MED.glob("[0-9][0-9][0-9] *.png"):
        capas_png[p.name] = p
    mp4 = {}
    pr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(FINAL), "-vf",
                           "scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    for n in range(max(ns) + 1):
        b = pr.stdout.read(W * H * 3)
        if n in ns:
            mp4[n] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.terminate()
    filas, txt = [], []
    for n in ns:
        base = bases[n]
        out = base.astype(np.float32)
        vis = R.visibles(n)
        for e in vis:
            if e["lugar"] in R.ARRIBA:
                x0, ya, x1, yb = e["caja"]
                im = R.clip(e["img"], x1 - x0, yb - ya, n - e["a"]) if e["img"].startswith("c:") else R.foto(e["img"], x1 - x0, yb - ya)
                out[ya:yb, x0:x1] = im
        sin_manu = out.copy()
        if n in idx:
            fr = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(MANU), "-vf",
                                 f"select=eq(n\\,{idx[n]}),scale=in_color_matrix=bt709:in_range=tv,format=rgba", "-frames:v", "1",
                                 "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True).stdout
            m = np.frombuffer(fr, np.uint8).reshape(H, W, 4).astype(np.float32)
            a = m[..., 3:] / 255
            out = out * (1 - a) + m[..., :3] * a
        for e in vis:
            if e["lugar"] in R.ARRIBA:
                continue
            x0, y0, x1, y1 = e["caja"]
            pp = next(p for nm, p in capas_png.items() if f" {e['lugar']} x{x0}y{y0}w{x1 - x0}h{y1 - y0} " in nm)
            c = np.asarray(Image.open(pp).convert("RGBA")).astype(np.float32)
            a = c[..., 3:] / 255
            out = out * (1 - a) + c[..., :3] * a
        sp = next((p for b, p in sub_pngs if b["a"] <= n < b["b"]), None)
        if sp:
            c = np.asarray(Image.open(sp).convert("RGBA")).astype(np.float32)
            a = c[..., 3:] / 255
            out = out * (1 - a) + c[..., :3] * a
        out = np.clip(np.round(out), 0, 255).astype(np.uint8)
        ref = mp4[n].astype(np.int16)
        d = np.abs(out.astype(np.int16) - ref)
        f = FILAS[n]
        zona = f if f else (0, 0)
        dz = d[zona[0]:zona[1]].mean() if f else float("nan")
        ds = np.abs(np.clip(np.round(sin_manu), 0, 255).astype(np.int16) - ref)[zona[0]:zona[1]].mean() if f else float("nan")
        y = R.P.SUB["base"] - 100
        txt.append(f"n={n} ({n / FPS:.2f}s) dif media total {d.mean():.2f} · zona de arriba {dz:.2f} (sin la persona recortada: {ds:.2f})"
                   f" · subtítulo {d[y:y + 140].mean():.2f} · >24 en {100 * (d.max(2) > 24).mean():.2f} % px")
        fila = np.concatenate([mp4[n], out, np.clip(d * 4, 0, 255).astype(np.uint8)], 1)
        filas.append(np.asarray(Image.fromarray(fila).resize((fila.shape[1] // 4, fila.shape[0] // 4))))
    Image.fromarray(np.concatenate(filas, 0)).save(dest, quality=85)
    return txt


def main():
    original = sys.argv[1]
    MED.mkdir(parents=True, exist_ok=True)
    ns = [int(x) for x in sys.argv[2:]]
    print("tramos con algo arriba:", TRAMOS, "cuadros:", sum(b - a for a, b in TRAMOS))
    for p in MED.glob("sub *.png"):
        p.unlink()
    sub_pngs = subs()
    print("subtítulos:", len(sub_pngs))
    shutil.copyfile(AX.T / "tmp/voz_mezcla.wav", VOZP)
    shutil.copyfile(AX.T / "tmp/musica_mezcla.wav", MUSP)
    bases = manu(ns)
    print("mov:", MANU.stat().st_size // 2 ** 20, "MB")
    xml(original, sub_pngs)
    if ns:
        for t in control(ns, bases, sub_pngs, Path(original).parent / "control_capas.jpg"):
            print(t)


if __name__ == "__main__":
    main()
