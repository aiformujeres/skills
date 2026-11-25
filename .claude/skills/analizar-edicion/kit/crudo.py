#!/usr/bin/env python3
"""Mide el crudo del cliente ANTES de editar (regla del 03/10/26, informe de errores frecuentes).

Lo que se descubrio 3 veces por separado (Mateo 02/10, Inmenta 02/10 y v7 03/10): el crudo del 06 de Persona guarda 24
cuadros reales como 30 y repite 1 de cada 5. Y el techo del crudo (cara chica, cuarto oscuro) se veia recien en la prueba.

uso:  python crudo.py <crudo> [girar] [salida.json]
      girar: 0 (no), 1 (transpose=1, el crudo de Persona viene acostado 1620x1080), 2 o 3 (los otros transpose).
             La rotacion que guarda el celular (Manu: -90) se aplica sola: girar es para el crudo acostado sin rotacion
Da:
  cuadros repetidos   diferencia media en gris 160 px de ancho contra el anterior < 0,15 (cada cuantos y desde cual)
  cuadros reales/s    cuadros distintos por segundo (24 con el crudo de Persona, aunque el archivo diga 30)
  cara                alto en % del alto del cuadro y centro y en % (Haar, mediana, 2 por segundo)
  brillo              luma media del cuadro y de la cara (0 a 1)
  textos_fondo        lo que el OCR lee en el crudo (cuadro, tapa de libro, remera): no es texto de la edicion.
                      Guardando el JSON como <prueba>/control/crudo.json, numeros.py lo saca solo de la tarjeta
                      (Manu 03/10: la tapa del libro y el cuadro "KEITH HARING" dieron letra de 322 px y 43 % fuera de zona)
Correr con el python del venv (~/.local/share/demucs-venv/bin/python): necesita numpy y cv2.
"""
import json, re, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

import numpy as np

UMBRAL = 0.15  # en gris 0-255: el ruido del sensor entre dos cuadros reales da mas; un cuadro repetido da ~0
KIT = Path(__file__).resolve().parent


def textos_fondo(v, rot, dur, tope=240):
    """OCR de Apple a 1 cuadro por segundo (o menos si el crudo es largo): cada texto con en cuantos cuadros aparece."""
    fps = min(1.0, tope / max(dur, 1))
    vistos = Counter()
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(v), "-vf",
                        f"{rot}fps={fps},scale='if(gt(iw,ih),1920,-2)':'if(gt(iw,ih),-2,1920)'",
                        "-q:v", "3", f"{td}/%05d.jpg"], check=True)
        fr = sorted(Path(td).glob("*.jpg"))
        for i in range(0, len(fr), 40):
            out = subprocess.run([str(KIT / "ocr"), *map(str, fr[i:i + 40])], capture_output=True, text=True).stdout
            for linea in out.splitlines():
                try:
                    d = json.loads(linea)
                except ValueError:
                    continue
                for x in d.get("textos", []):
                    if x.get("c", 0) >= 0.5 and len(re.sub(r"[^A-Za-zÁÉÍÓÚÑÜáéíóúñü]", "", x["t"])) >= 3:
                        vistos[x["t"].strip()] += 1
    return [{"texto": t, "cuadros": n} for t, n in vistos.most_common()]


def probe(v):
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height,r_frame_rate,nb_frames:stream_side_data=rotation"
                                            ":format=duration", "-of", "json", str(v)]))
    s = o["streams"][0]
    a, b = s["r_frame_rate"].split("/")
    w, h = int(s["width"]), int(s["height"])
    rot = next((int(x["rotation"]) for x in s.get("side_data_list", []) if "rotation" in x), 0)
    if rot % 180:          # el celular guarda el vertical acostado con rotacion -90: ffmpeg ya lo endereza al leer
        w, h = h, w
    return w, h, float(a) / float(b), float(o["format"]["duration"])


def cuadros(v, filtro, w, h):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-vf", filtro, "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    n = w * h
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w)
    p.wait()


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return
    v = Path(a[0])
    girar = int(a[1]) if len(a) > 1 and a[1].isdigit() else 0
    salida = next((Path(x) for x in a[1:] if x.endswith(".json")), None)
    W, H, fps, dur = probe(v)
    if girar in (1, 2, 3):
        W, H = H, W
    rot = f"transpose={girar}," if girar in (1, 2, 3) else ""
    # 1) cuadros repetidos, a 160 px de ancho
    w1 = 160; h1 = int(round(H * w1 / W / 2)) * 2
    dif, prev = [], None
    for f in cuadros(v, f"{rot}scale={w1}:{h1}", w1, h1):
        x = f.astype(np.float32)
        dif.append(999.0 if prev is None else float(np.abs(x - prev).mean()))
        prev = x
    n = len(dif)
    rep = [i for i, d in enumerate(dif) if d < UMBRAL]
    pasos = Counter(b - a for a, b in zip(rep, rep[1:]))
    cada = pasos.most_common(1)[0][0] if pasos else None
    # 2) cara y brillo, 2 cuadros por segundo a 540 px de ancho
    import cv2
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    w2 = 540; h2 = int(round(H * w2 / W / 2)) * 2
    altos, ys, luz, luz_cara = [], [], [], []
    for g in cuadros(v, f"{rot}fps=2,scale={w2}:{h2}", w2, h2):
        luz.append(float(g.mean()) / 255)
        fs = det.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
        if len(fs):
            x, y, w, h = max(fs, key=lambda r: r[2])
            altos.append(h / h2); ys.append((y + h / 2) / h2)
            luz_cara.append(float(g[y:y + h, x:x + w].mean()) / 255)
    med = lambda xs, k=1: round(float(np.median(xs)) * k, 1) if xs else None
    r = {"video": str(v), "w": W, "h": H, "fps_archivo": round(fps, 2), "dur_s": round(dur, 2), "cuadros": n,
         "repetidos": len(rep), "repetidos_pct": round(100 * len(rep) / n, 1) if n else None,
         "repite_cada": cada, "primer_repetido": rep[0] if rep else None,
         "cuadros_reales_s": round((n - len(rep)) / dur, 2) if dur else None,
         "cara_alto_pct": med(altos, 100), "cara_y_pct": med(ys, 100),
         "con_cara_pct": round(100 * len(altos) / max(1, len(luz))),
         "brillo": round(float(np.mean(luz)), 2) if luz else None, "brillo_cara": med(luz_cara)}
    r["textos_fondo"] = textos_fondo(v, rot, dur)
    if salida:
        salida.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps({k: x for k, x in r.items() if k != "textos_fondo"}, ensure_ascii=False))
    aviso = []
    if r["repetidos_pct"] and r["repetidos_pct"] >= 2:
        aviso.append(f"REPITE {r['repetidos_pct']} % de los cuadros (1 cada {cada}, desde el {r['primer_repetido']}): "
                     f"son {r['cuadros_reales_s']} reales por segundo. Renderizar desde los cuadros reales, no a "
                     f"{round(fps)} con repetidos (control.md §8)")
    if r["cara_alto_pct"] is not None:
        aviso.append(f"cara {r['cara_alto_pct']} % del alto del crudo (Haar, caja algo mas grande que la cara), centro "
                     f"y {r['cara_y_pct']} %: compararla con la referencia y avisar el techo")
    if r["brillo"] is not None and r["brillo"] < 0.25:
        aviso.append(f"cuarto oscuro (brillo {r['brillo']}): techo del crudo, avisarlo antes")
    if r["textos_fondo"]:
        aviso.append(f"{len(r['textos_fondo'])} textos en el fondo del crudo (" +
                     ", ".join(x["texto"] for x in r["textos_fondo"][:5]) + "): con el JSON en <prueba>/control/"
                     "crudo.json, numeros.py --comparar los saca de la tarjeta")
    print("\n".join(aviso))


if __name__ == "__main__":
    main()
