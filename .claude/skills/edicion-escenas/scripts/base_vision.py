#!/usr/bin/env python3
"""base.py de edicion-casaubon con la cara medida por Vision (Apple) en vez de Haar frontal.
uso: CARA_ALTO=.. CARA_Y=.. CARPETA=escenas ~/.local/share/demucs-venv/bin/python base_vision.py <T> [--sin-palabras]
Por qué: en el podcast Manu está de 3/4 y Haar frontal lo encuentra en 2 de 33 cuadros (19/10/26). Vision lo ve de perfil.
Mismos cuadros que base.medir_cara; devuelve (alto, cx, cy, ancho, alto_cuadro) con la mediana. Si Vision tampoco
alcanza (< 5 cuadros), usa CARA_FIJA="alto,cx,cy" del entorno (en px del crudo) si está.
Corte desordenado (gancho primero: cortes.txt no va hacia adelante en el crudo): base.py exige un mapa que avance
("el mapa tiene que ir hacia adelante"). Entonces arma <T>/tmp/base_orden/ con el crudo de las piezas ya en el orden
de salida (cuadros exactos, mismo fps) y un cortes.txt equivalente, y le pasa a base.py esa carpeta con
CARPETA=<T>/escenas (absoluta): el mapa de cuadros sale idéntico al que daría el crudo original.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path.home() / ".claude/skills/edicion-casaubon/scripts"))
import base  # noqa: E402

SWIFT = Path(__file__).with_name("caras.swift")


def medir_cara_vision(crudo, giro, P):
    ts = []
    for o, a, b in P:
        ts += list(np.linspace(a + 0.1, b - 0.1, 3))
    ts = ts[:: max(1, len(ts) // 36)]
    with tempfile.TemporaryDirectory() as d:
        f = None
        for i, t in enumerate(ts):
            f = base.cuadro_crudo(crudo, giro, t)
            if f is not None:
                cv2.imwrite(f"{d}/{i:04d}.jpg", f)
        subprocess.run(["swift", str(SWIFT), d, f"{d}/caras.json"], check=True)
        cajas = json.load(open(f"{d}/caras.json")).values()
    hs = [h for x, y, w, h in cajas]; xs = [x + w / 2 for x, y, w, h in cajas]; ys = [y + h / 2 for x, y, w, h in cajas]
    print(f"Vision: cara en {len(hs)} de {len(ts)} cuadros")
    if len(hs) < 5:
        fija = os.environ.get("CARA_FIJA")
        if not fija:
            sys.exit(f"Vision tampoco encontró la cara ({len(hs)} de {len(ts)}). Pasar CARA_FIJA=alto,cx,cy")
        h, cx, cy = map(float, fija.split(","))
        print(f"AVISO: uso la cara fija {h},{cx},{cy}")
        return h, cx, cy, f.shape[1], f.shape[0]
    return float(np.median(hs)), float(np.median(xs)), float(np.median(ys)), f.shape[1], f.shape[0]


def ordenar(T):
    P, tot = base.piezas(T)
    if all(P[i][1] <= P[i + 1][1] for i in range(len(P) - 1)):
        return T
    crudo = T / "crudo/crudo.mov"
    fps, arr = base.probe(crudo)
    T2 = T / "tmp/base_orden"
    (T2 / "crudo").mkdir(parents=True, exist_ok=True); (T2 / "salida").mkdir(exist_ok=True)
    if not (T2 / "tmp").exists():
        (T2 / "tmp").symlink_to(T / "tmp")
    for f in ("spec.py",):
        if (T / f).exists():
            (T2 / f).write_text((T / f).read_text())
    lineas, lista, K = [], [], 0
    for i, (o, a, b) in enumerate(P):
        J = max(0, int(np.floor((a + arr) * fps)) - 1)
        L = int(np.ceil((b - a) * fps)) + 4
        pz = T2 / f"crudo/p{i:02d}.mov"
        base.sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{(J - 0.3) / fps:.6f}", "-i", str(crudo),
                 "-an", "-frames:v", str(L), "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p",
                 "-r", f"{fps:.6f}", str(pz)])
        n = int(base.sh(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                         "stream=nb_read_frames", "-of", "csv=p=0", str(pz)]).strip().split(",")[0])
        if n < L - 1:
            sys.exit(f"pieza {i}: {n} cuadros de {L}")
        a2 = a + arr - (J - K) / fps
        lineas.append(f"{o:9.6f}  crudo {a2:.6f}- {a2 + (b - a):.6f} ({b - a:.3f})")
        lista.append(f"file '{pz.name}'")
        K += n
    (T2 / "crudo/lista.txt").write_text("\n".join(lista) + "\n")
    base.sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(T2 / "crudo/lista.txt"),
             "-c", "copy", str(T2 / "crudo/crudo.mov")])
    (T2 / "salida/cortes.txt").write_text("\n".join(lineas) + f"\ntotal {tot:.3f}\n")
    print(f"corte desordenado: crudo en orden de salida en {T2}/crudo/crudo.mov ({K} cuadros)")
    return T2


base.medir_cara = medir_cara_vision
T = Path(sys.argv[1]).expanduser().resolve()
T2 = ordenar(T)
if T2 != T:
    base.CARPETA = str(T / base.CARPETA)
    sys.argv[1] = str(T2)
base.main()
