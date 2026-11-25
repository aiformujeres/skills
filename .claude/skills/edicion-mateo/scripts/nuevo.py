#!/usr/bin/env python3
"""Arma la carpeta de un video estilo Mateo y su trabajo/config.py.
~/.local/share/demucs-venv/bin/python nuevo.py --carpeta "<cliente>/03-produccion/AAAA-MM-DD <Cliente> estilo Mateo" \\
    --crudo video.MP4 [--voz audio.m4a] --cliente Manu --tema "La guerra del arte" [--broll "/Volumes/.../B-Roll"] \\
    [--musica <id del catálogo> --desde 8] [--fecha AAAA-MM-DD] [--actualizar]
Crea <carpeta>/{crudo, trabajo/{tmp,palabras,pinterest}, control/cortes, salida, premiere}; enlaza el crudo y la voz en
crudo/ (no mueve ni copia: si ya están adentro de crudo/ los deja); mide fps y tamaño; con --voz mide el DESFASE
(audio aparte = cámara + DESFASE) por correlación de las dos pistas; escribe trabajo/config.py y copia los scripts y
las plantillas (tomas.py, plan.py) a trabajo/. Lo que ya existe en trabajo/ no se pisa, salvo los scripts con --actualizar
(config.py, tomas.py y plan.py nunca)."""
import argparse, datetime, json, os, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent
SCRIPTS = ["comun.py", "transcribir.py", "cortar.py", "linea.py", "movimiento.py", "mascaras.py", "imagenes.py",
           "hoja_pinterest.py", "render.py", "mezcla.py", "armar_xml.py", "completar_paquete.py", "empaquetar.py",
           "pinterest.sh", "liviano.sh", "recorte_lote", "recorte_lote.swift"]


def probe(p):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", str(p)],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    num, den = map(int, r["r_frame_rate"].split("/"))
    rot = next((abs(int(s.get("rotation", 0))) for s in r.get("side_data_list", [])), 0)
    w, h = (r["height"], r["width"]) if rot in (90, 270) else (r["width"], r["height"])
    return w, h, num, den


def audio(p, sr, dur):
    import numpy as np
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-t", str(dur), "-i", str(p), "-vn", "-ac", "1", "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32)


def desfase(cam, voz, dur=240):
    """D tal que tiempo de voz = tiempo de cámara + D: pico de la correlación (FFT) a 8 kHz, refinado a 48 kHz."""
    import numpy as np

    def pico(a, b, sr, centro=None, ventana=None):
        n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
        c = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)     # c[L] = sum b[i+L] a[i]
        lags = np.arange(n); lags[lags > n // 2] -= n
        if centro is not None:
            ok = np.abs(lags - centro * sr) <= ventana * sr
            c, lags = c[ok], lags[ok]
        k = int(np.argmax(np.abs(c)))
        return lags[k] / sr, float(np.abs(c[k]) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
    d0, q = pico(audio(cam, 8000, dur), audio(voz, 8000, dur), 8000)
    d1, q = pico(audio(cam, 48000, 60), audio(voz, 48000, 60 + abs(d0) + 1), 48000, d0, 0.01) if d0 >= 0 else (d0, q)
    return round(d1, 4), q


def enlazar(src, crudo_dir):
    src = Path(src).expanduser().resolve()
    assert src.exists(), f"no está {src}"
    if src.parent == crudo_dir.resolve():
        return src.name
    dest = crudo_dir / src.name
    if not dest.exists():
        os.symlink(src, dest)
    return src.name


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--carpeta", required=True)
    ap.add_argument("--crudo", required=True)
    ap.add_argument("--voz")
    ap.add_argument("--cliente", required=True)
    ap.add_argument("--tema", required=True)
    ap.add_argument("--broll")
    ap.add_argument("--musica", default="")
    ap.add_argument("--desde", type=float, default=0.0)
    ap.add_argument("--fecha", default=datetime.date.today().isoformat())
    ap.add_argument("--actualizar", action="store_true", help="vuelve a copiar los scripts (no config/tomas/plan)")
    a = ap.parse_args()

    P = Path(a.carpeta).expanduser().resolve()
    for d in ("crudo", "trabajo/tmp", "trabajo/palabras", "trabajo/pinterest", "control/cortes", "salida", "premiere"):
        (P / d).mkdir(parents=True, exist_ok=True)
    T = P / "trabajo"
    crudo = enlazar(a.crudo, P / "crudo")
    w, h, num, den = probe(P / "crudo" / crudo)
    print(f"crudo: {crudo}  {w}x{h}  {num}/{den} = {num / den:.3f} cps")
    if (w, h) != (1080, 1920):
        print(f"OJO: el crudo es {w}x{h}; LUGARES, SUB y el render están medidos para 1080x1920 vertical")
    if a.voz:
        voz = enlazar(a.voz, P / "crudo")
        D, q = desfase(P / "crudo" / crudo, P / "crudo" / voz)
        print(f"DESFASE {D} s (audio aparte = cámara + DESFASE; correlación {q:.2f}{' BAJA: medir a mano' if q < 0.2 else ''})")
        if not (T / "voz.m4a").exists() and Path(voz).suffix.lower() == ".m4a":
            os.symlink(Path("..") / "crudo" / voz, T / "voz.m4a")
        voz_rel = "voz.m4a" if (T / "voz.m4a").exists() else f"../crudo/{voz}"
    else:
        D, voz_rel = 0.0, f"../crudo/{crudo}"

    cfg = T / "config.py"
    if cfg.exists():
        print("config.py ya existe: no se toca. Valores medidos:", dict(CRUDO=crudo, DESFASE=D, FPS=f"{num}/{den}"))
    else:
        s = (SKILL / "config_plantilla.py").read_text()
        for k, v in dict(CLIENTE=a.cliente, TEMA=a.tema, FECHA=a.fecha, CRUDO=f"../crudo/{crudo}", VOZ=voz_rel,
                         DESFASE=D, FPS_NUM=num, FPS_DEN=den, BROLL_RAIZ=repr(a.broll) if a.broll else "None",
                         MUSICA=a.musica, MUSICA_DESDE=a.desde).items():
            s = s.replace("{" + k + "}", str(v))
        cfg.write_text(s)
        print("->", cfg)
    for src, dest in (("tomas_plantilla.py", "tomas.py"), ("plan_plantilla.py", "plan.py")):
        if not (T / dest).exists():
            shutil.copyfile(SKILL / src, T / dest)
    for f in SCRIPTS:
        if a.actualizar or not (T / f).exists():
            shutil.copy2(SKILL / f, T / f)
    print("scripts en", T)
    print("siguiente: cd", repr(str(T)), "&& ~/.local/share/whisper-venv/bin/python transcribir.py")


if __name__ == "__main__":
    main()
