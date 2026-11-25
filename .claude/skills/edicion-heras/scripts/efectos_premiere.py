#!/usr/bin/env python3
"""Efectos de sonido como un clip por efecto para la secuencia editable (pedido 29/09/26: los whoosh y los golpes
tapaban la voz). Mismos efectos y tiempos que pista_efectos.wav de stems_premiere.py, con el volumen bajado por tipo:
whoosh y riser -10 dB, golpes -8 dB, el resto (pops, clics, tics, dings, brillos) -4 dB.

uso: ~/.local/share/demucs-venv/bin/python efectos_premiere.py [carpeta_salida]
Deja efectos/NN_nombre.wav y efectos.json (inicio en la secuencia redondeado al cuadro + pista). Cada .wav arranca con
el silencio que falta hasta el tiempo exacto, asi el golpe cae en el mismo lugar que en el video aunque Premiere
ponga los clips en cuadros enteros.
"""
import json, os, sys
from pathlib import Path

import numpy as np
import soundfile as sf

os.environ["MUSICA"] = "A"
import heras as Hh  # noqa: E402

SR, FPS, INTRO = Hh.SR, Hh.FPS, getattr(Hh.S, "INTRO_S", 1.2)
BAJAR_DB = [("whoosh", -10), ("riser", -10), ("impacto", -8)]
RESTO_DB = -4


def bajar_db(nombre):
    if hasattr(Hh.S, "AJUSTE_EFECTOS"):
        return 0   # el spec ya los baja por tipo al mezclar
    return next((db for clave, db in BAJAR_DB if clave in nombre), RESTO_DB)


def main(dest, pista_base=3):
    dest = Path(dest)
    (dest / "efectos").mkdir(parents=True, exist_ok=True)
    ctx = Hh.preparar()
    lin = ctx["lin"]
    voz, _ = sf.read(Hh.TMP / "voz.wav", dtype="float32")
    plan = Hh.S.plan(ctx["at"], ctx["fin_bloque"], lin.dur)
    st = {}
    mix = Hh.mezclar(voz, lin, plan["sonido"], lin.dur, stems=st)
    g = 10 ** ((-14.0 - Hh.lufs_de(mix)) / 20)   # la misma ganancia que stems_premiere.py
    # los tics de un contador van en un solo clip (29/09/26: 69 de 123 efectos eran tics de 18 ms y Premiere se cae
    # si se importan cientos de archivos)
    efectos = []
    for t0, x, nombre in sorted(st["efectos"], key=lambda e: e[0]):
        if nombre == "tic" and efectos and efectos[-1][2] == "tics" and t0 - efectos[-1][3] < 0.5:
            a0, ax, _, _ = efectos[-1]
            i = int(round((t0 - a0) * SR))
            y = np.zeros((max(len(ax), i + len(x)), ax.shape[1]), np.float32)
            y[:len(ax)] += ax; y[i:i + len(x)] += x
            efectos[-1] = (a0, y, "tics", t0 + len(x) / SR)
        else:
            efectos.append((t0, x, "tics" if nombre == "tic" else nombre, t0 + len(x) / SR))
    items, fines = [], []
    for k, (t0, x, nombre, _) in enumerate(efectos):
        t = INTRO + t0
        cuadro = int(t * FPS)
        pad = int(round((t - cuadro / FPS) * SR))
        db = bajar_db(nombre)
        y = np.concatenate([np.zeros((pad, 2), np.float32), x * g * 10 ** (db / 20)])
        ruta = dest / "efectos" / f"{os.environ.get('PREFIJO', '')}{k:02d}_{nombre}.wav"
        sf.write(ruta, np.clip(y, -1, 1), SR)
        ini, fin = cuadro / FPS, cuadro / FPS + len(y) / SR
        for c, f in enumerate(fines):
            if ini >= f:
                fines[c] = fin; carril = c; break
        else:
            fines.append(fin); carril = len(fines) - 1
        items.append(dict(ruta=str(ruta), nombre=ruta.name, ini=ini, fin=round(fin, 3), pista=pista_base + carril, db=db))
    (dest / "efectos.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
    print(f"{len(items)} efectos en {len(fines)} pistas (A{pista_base + 1}-A{pista_base + len(fines)})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / "premiere_editable"))
