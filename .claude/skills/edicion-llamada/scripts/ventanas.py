#!/usr/bin/env python3
"""Paso 3 de edicion-llamada: las dos ventanas de la llamada desde la fuente (4K o lo que sea), sin recorrer la fuente entera.

uso:
  ventanas.py <T> medir            proxies livianos (960x540, 4 cps) de los tramos y medianas de cara (Haar): sugiere recortes
  ventanas.py <T>                  arma <T>/llamada/: media/manu.mp4 y media/conductor.mp4 (950x630 o "tam", 48 cps), voz, música,
                                   palabras.json y encuadre.json

Lee de <T>/spec.py: FUENTE_4K, TRAMOS_FUENTE [(crudo desde, crudo hasta, sumar)] y VENTANAS = {
  "a": {"recorte": [x, y, w, h], "tam": [950, 630]},    # en px de la fuente; recorte fijo para todo el clip (Naza no hace zoom)
                                                         # "tam" = ventana en el vertical (si falta, 950x630; mismo ancho/alto que w/h)
  "b": {"recorte": [x, y, w, h], "tramos": [(ini, fin), ...]}}   # segundos de la fuente donde el otro ESCUCHA
Ventana A = la voz (mapa de cuadros como base.py: cuadro n -> pieza (o, a, b) de tmp/piezas.json -> crudo a + t - o -> fuente).
Ventana B = reacción: avanza por los tramos de escucha y salta en los mismos cortes que A (pieza que no entra en lo que
queda de un tramo, pasa al siguiente). Cada pieza se saca con -ss antes de -i, recortada y escalada de una vez.
"""
import json, re, runpy, shutil, subprocess, sys
from pathlib import Path

FPS = 48            # salida: 48 sobre base de 24 reales (LISTA_COMUN a10), cada cuadro dos veces
W, H = 950, 630     # ventana por defecto (juez 1 de la prueba AREI: 950x370 dejaba el 40 % de abajo negro; ver Estilo.tsx VENTANA)
PY = Path.home() / ".local/share/demucs-venv/bin/python"


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"falló: {' '.join(map(str, cmd))[:300]}\n{r.stderr[-800:]}")
    return r.stdout


def a_fuente(c, tramos):
    for d, h, s in tramos:
        if d - 0.01 <= c <= h + 0.01:
            return c + s
    sys.exit(f"crudo {c:.2f} fuera de TRAMOS_FUENTE")


def sacar(fuente, ini, n, rec, out, tam=(W, H)):
    x, y, w, h = rec
    W_, H_ = tam
    if abs(w / h - W_ / H_) > 0.02:
        sys.exit(f"recorte {rec} no tiene la proporción de la ventana {W_}x{H_}")
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-hwaccel", "videotoolbox", "-ss", f"{ini:.4f}", "-i", fuente,
        "-frames:v", str(n), "-an", "-vf", f"crop={w}:{h}:{x}:{y},scale={W_}:{H_}:flags=lanczos,fps={FPS},format=yuv420p",
        "-r", str(FPS), "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-g", str(FPS),
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(out)])


def unir(partes, out):
    lista = out.with_suffix(".txt")
    lista.write_text("".join(f"file '{p}'\n" for p in partes))
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(out)])
    lista.unlink()
    for p in partes:
        p.unlink()


def medir(T, S):
    import numpy as np
    import cv2
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    P = json.load(open(T / "tmp/piezas.json"))
    fa = [a_fuente(a, S["TRAMOS_FUENTE"]) for o, a, b in P] + [a_fuente(b, S["TRAMOS_FUENTE"]) for o, a, b in P]
    tramos = [("a", min(fa) - 0.5, max(fa) + 0.5)] + [(f"b{i}", i0, i1) for i, (i0, i1) in
                                                      enumerate(S.get("VENTANAS", {}).get("b", {}).get("tramos", []))]
    d = T / "tmp/ventanas"; d.mkdir(parents=True, exist_ok=True)
    k = int(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0",
                S["FUENTE_4K"]]).strip()) / 960
    for nom, i0, i1 in tramos:
        p = d / f"prox_{nom}.mp4"
        if not p.exists():
            sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-hwaccel", "videotoolbox", "-ss", f"{i0:.2f}", "-i",
                S["FUENTE_4K"], "-t", f"{i1 - i0:.2f}", "-an", "-vf", "fps=4,scale=960:540", "-c:v", "libx264",
                "-crf", "20", str(p)])
        cap, caras, prev, cortes, i = cv2.VideoCapture(str(p)), [], None, [], 0
        while True:
            ok, f = cap.read()
            if not ok:
                break
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            s = cv2.resize(g, (96, 54)).astype(float)
            if prev is not None and abs(s - prev).mean() > 12:
                cortes.append(round(i0 + i / 4, 2))
            prev = s
            caras += [(x + w / 2, y + h / 2, h) for x, y, w, h in casc.detectMultiScale(g, 1.1, 5, minSize=(40, 40))]
            i += 1
        print(f"{nom} {i0:.1f}-{i1:.1f}: cambios de toma {cortes or 'ninguno'}")
        if caras:
            # agrupar por x (puede haber varias personas): cada grupo, mediana en px de la fuente
            caras.sort()
            grupos, g0 = [], [caras[0]]
            for c in caras[1:]:
                (g0.append(c) if c[0] - g0[-1][0] < 80 else (grupos.append(g0), g0 := [c]))
            grupos.append(g0)
            for g in grupos:
                if len(g) < 4:
                    continue
                cx, cy, ch = (np.median([c[j] for c in g]) * k for j in range(3))
                alto = ch * H / 240           # cara (caja de Haar) de 240 px en la ventana de 370
                ancho = alto * W / H
                print(f"   cara x {cx:.0f} y {cy:.0f} alto {ch:.0f} ({len(g)} cuadros) -> recorte "
                      f"[{cx - ancho / 2:.0f}, {cy - 0.54 * alto:.0f}, {ancho:.0f}, {alto:.0f}]")
    print(f"proxies en {d}: mirarlos en hoja (vistazo.py) antes de fijar VENTANAS en spec.py")


def armar(T, S):
    V = S["VENTANAS"]
    C = T / "llamada"
    m = C / "remotion/public/media"
    m.mkdir(parents=True, exist_ok=True)
    tmp = T / "tmp/ventanas"; tmp.mkdir(parents=True, exist_ok=True)
    P = json.load(open(T / "tmp/piezas.json"))
    dur = float(re.search(r"total\s+([\d.]+)", (T / "salida/cortes.txt").read_text()).group(1))
    marcas = [round(o * FPS) for o, a, b in P] + [round(dur * FPS)]
    libres = [list(t) for t in V["b"]["tramos"]]
    pa, pb = [], []
    for k, (o, a, b) in enumerate(P):
        n = marcas[k + 1] - marcas[k]
        ini = a_fuente(a, S["TRAMOS_FUENTE"])
        sacar(S["FUENTE_4K"], ini, n, V["a"]["recorte"], tmp / f"a{k:02d}.mp4", V["a"].get("tam", (W, H))); pa.append(tmp / f"a{k:02d}.mp4")
        largo = n / FPS + 0.1
        while libres and libres[0][1] - libres[0][0] < largo:
            libres.pop(0)
        if not libres:
            sys.exit("los tramos de escucha de la ventana B no alcanzan: sumar tramos en VENTANAS['b']['tramos']")
        sacar(S["FUENTE_4K"], libres[0][0], n, V["b"]["recorte"], tmp / f"b{k:02d}.mp4", V["b"].get("tam", (W, H))); pb.append(tmp / f"b{k:02d}.mp4")
        print(f"pieza {k:2d} {o:6.2f} s, {n:4d} cuadros: A {ini:8.2f}  B {libres[0][0]:8.2f}")
        libres[0][0] += largo
    unir(pa, m / "manu.mp4")
    unir(pb, m / "conductor.mp4")
    n_real = int(sh(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                     "stream=nb_read_frames", "-of", "csv=p=0", str(m / "manu.mp4")]).split()[0])
    for f in ("voz.wav", "musica_bus.wav"):
        if (T / "tmp" / f).exists():
            shutil.copy(T / "tmp" / f, C / f)
    shutil.copy(T / "tmp/palabras_salida.json", C / "palabras.json")
    json.dump({"dur": dur, "fps": FPS, "cuadros": marcas[-1], "ventana": {"a": list(V["a"].get("tam", (W, H))), "b": list(V["b"].get("tam", (W, H)))}, "cara": {"barbilla": 0},
               "recortes": {"a": V["a"]["recorte"], "b": V["b"]["recorte"]}}, open(C / "encuadre.json", "w"), indent=1)
    print(f"listo: manu.mp4 y conductor.mp4 ({n_real} cuadros, esperados {marcas[-1]}), {dur:.2f} s")
    if abs(n_real - marcas[-1]) > 1:
        sys.exit("ERROR: los cuadros de la ventana no coinciden con la duración")


if __name__ == "__main__":
    T = Path(sys.argv[1]).resolve()
    S = runpy.run_path(str(T / "spec.py"))
    medir(T, S) if len(sys.argv) > 2 and sys.argv[2] == "medir" else armar(T, S)
