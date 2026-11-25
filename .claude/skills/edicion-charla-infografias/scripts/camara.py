#!/usr/bin/env python3
"""Cámara de edicion-charla-infografias: dos recortes del mismo crudo que siguen a quien da la charla.

uso: ~/.local/share/demucs-venv/bin/python camara.py <T> [--groq]
<T> = carpeta de trabajo de edicion-heras con `heras.py --solo-audio` ya corrido (salida/cortes.txt, tmp/voz.wav,
tmp/musica_bus.wav, tmp/palabras_salida.json, crudo/crudo.mov, spec.py). Deja en <T>/charla-infografias/:
  remotion/public/media/camara_ws.mp4   plano general: escala ESC_WS (alto entero del cuadro), sigue la cara en x
  remotion/public/media/camara_cu.mp4   plano cerrado: escala ESC_CU, centro de la cara en y CU_Y del alto
  encuadre.json                         dur, cortes_toma, crudo y por plano escala y cara (x, y, alto, barbilla)
  caras.json                            todas las caras a 5 cps (caras_todas, Vision)
  voz.wav, musica_bus.wav, palabras.json, palabras.txt

Por qué no base.py de edicion-casaubon (19/10/26): base.py hace UN encuadre fijo con la cara medida; en una charla el
orador camina por el escenario (en la UTN, x 1350-1750 del 1080p) y la referencia alterna plano general y cerrado.
Mismo mapa de cuadros que base.py y que la voz: crudo = a + (n/30 - o) de su pieza + arranque del audio.
Techo de ampliación (medido en la UTN, cámara 1080p): x1,78 nítido, x2,4 bien, x3,0 empieza a ablandar. Nunca > 3,0.
Palabras: por defecto las del motor de Heras (tmp/palabras_salida.json, tiempos de la transcripción del crudo pasados a
la salida) con el arranque corrido al ataque de la energía; --groq usa base.palabras (Groq + correcciones).
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path.home() / ".claude/skills/edicion-casaubon/scripts"))
import base as B0  # noqa: E402  (piezas, probe, sh, energia_db, palabras)

SK = Path(__file__).resolve().parent
FPS, W, H = 30, 1080, 1920
ESC_WS = float(os.environ.get("ESC_WS", 1.778))     # 1080 / 1920 * 1920 / 1080: alto entero del cuadro 16:9
ESC_CU = float(os.environ.get("ESC_CU", 2.7))
CU_Y = float(os.environ.get("CU_Y", 0.33))          # centro de la cara en el plano cerrado (fracción del alto)
SIG_WS, SIG_CU = 0.7, 0.5                           # suavizado gaussiano del seguimiento (s, sobre el tiempo del crudo)
TECHO = 3.0
CARPETA = os.environ.get("CARPETA", "charla-infografias")
# color del aula (19/10/26, juez + Leandro): saca el verde de los tubos, baja un poco los blancos (p98 232 -> 215) y sube el
# contraste en sombras sin bajar la cara (L de la cara -1 a -2). SIN viñeta (descartada, analizar-edicion control.md §10).
# Medido contra la ref DeSdKYFJ7rN: pared a* -6,5 -> -1, b* +3 -> +7 (la ref es luz de escenario, a* +7 b* +17: no se copia
# entera). COLOR="" para no tocar el color; viene también en estilo.json "camara.color".
COLOR = os.environ.get("COLOR", json.load(open(SK.parent / "estilo.json")).get("camara", {}).get("color", ""))


def medir_caras(crudo, C):
    js = C / "caras.json"
    if js.exists() and js.stat().st_mtime > crudo.stat().st_mtime:
        return json.load(open(js))
    tmp = C / "tmp_caras"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(crudo), "-vf", "fps=5", "-q:v", "3",
                    str(tmp / "%04d.jpg")], check=True)
    binario = SK / "caras_todas"
    cmd = [str(binario)] if binario.exists() else ["swift", str(SK / "caras_todas.swift")]
    subprocess.run(cmd + [str(tmp), str(js)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return json.load(open(js))


def seguir(caras, dur_crudo, salto=250, min_alto=35):
    """Una cara por muestra (5 cps): la más cercana a la anterior; sin cara o con salto grande, hueco. Devuelve
    (t, cx, cy) con huecos interpolados y el alto mediano."""
    ks = sorted(caras)
    t = np.array([(int(k) - 1) / 5 for k in ks])
    cx, cy, hs = np.full(len(ks), np.nan), np.full(len(ks), np.nan), []
    prev = None
    for i, k in enumerate(ks):
        cand = [c for c in caras[k] if c[3] >= min_alto]
        if not cand:
            continue
        if prev is None:
            c = max(cand, key=lambda c: c[3])
        else:
            c = min(cand, key=lambda c: abs(c[0] + c[2] / 2 - prev[0]) + abs(c[1] + c[3] / 2 - prev[1]))
            if abs(c[0] + c[2] / 2 - prev[0]) > salto:
                continue
        cx[i], cy[i] = c[0] + c[2] / 2, c[1] + c[3] / 2
        hs.append(c[3])
        prev = (cx[i], cy[i])
    ok = ~np.isnan(cx)
    print(f"caras: {ok.sum()} de {len(ks)} muestras con la cara del orador; alto mediano {np.median(hs):.0f} px")
    cx = np.interp(t, t[ok], cx[ok])
    cy = np.interp(t, t[ok], cy[ok])
    return t, cx, cy, float(np.median(hs))


def main():
    T = Path(sys.argv[1]).expanduser().resolve()
    C = T / CARPETA
    MEDIA = C / "remotion/public/media"
    MEDIA.mkdir(parents=True, exist_ok=True)
    assert ESC_WS <= TECHO and ESC_CU <= TECHO, f"escala por encima del techo x{TECHO}: la imagen sale blanda"
    crudo = T / "crudo/crudo.mov"
    giro = B0.spec_valor(T, "GIRO", "transpose=1") or "null"
    P, tot = B0.piezas(T)
    fps_src, arr = B0.probe(crudo)
    v = json.loads(B0.sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,color_transfer,nb_frames:format=duration", "-of", "json", str(crudo)]))
    sw, shh = v["streams"][0]["width"], v["streams"][0]["height"]
    if giro != "null" and "transpose" in giro:
        sw, shh = shh, sw
    if v["streams"][0].get("color_transfer") in ("arib-std-b67", "smpte2084"):
        sys.exit("crudo HDR: pasarlo antes a SDR con `comun.py sdr` (este script no convierte)")
    dur_crudo = float(v["format"]["duration"])
    n_crudo = int(v["streams"][0].get("nb_frames") or round(dur_crudo * fps_src))

    # --- seguimiento (tiempo del crudo, a 30 cps)
    tm, cxm, cym, hcara = seguir(medir_caras(crudo, C), dur_crudo)
    tg = np.arange(0, dur_crudo, 1 / 30)
    cx30, cy30 = np.interp(tg, tm, cxm), np.interp(tg, tm, cym)
    pista = {}
    for nombre, esc, sig in (("ws", ESC_WS, SIG_WS), ("cu", ESC_CU, SIG_CU)):
        px = gaussian_filter1d(cx30, sig * 30, mode="nearest")
        py = gaussian_filter1d(cy30, 1.5 * 30, mode="nearest")
        vw, vh = W / esc, H / esc                       # ventana en px del crudo
        x0 = np.clip(px - vw / 2, 0, sw - vw)
        y0 = np.zeros_like(py) if nombre == "ws" else np.clip(py - CU_Y * vh, 0, max(0, shh - vh))
        pista[nombre] = (esc, x0, y0)

    def en(tc, arr_):
        return arr_[min(len(arr_) - 1, max(0, int(round(tc * 30))))]

    # --- mapa de cuadros (mismo que la voz) y dónde queda la cara en cada plano
    N = round(tot * FPS)
    mapa, tcs = [], []
    for n in range(N):
        t = n / FPS
        o, a, b = max((p for p in P if p[0] <= t + 1e-9), key=lambda p: p[0])
        tc = a + (t - o)
        tcs.append(tc)
        mapa.append(min(max(0, round((tc + arr) * fps_src)), max(0, n_crudo - 1)))
    assert all(mapa[i] <= mapa[i + 1] for i in range(N - 1)), "el mapa tiene que ir hacia adelante"
    necesarios = {}
    for n, k in enumerate(mapa):
        necesarios.setdefault(k, []).append(n)

    planos = {}
    for nombre, (esc, X0, Y0) in pista.items():
        fx = np.array([(en(tc, cx30) - en(tc, X0)) * esc for tc in tcs])
        fy = np.array([(en(tc, cy30) - en(tc, Y0)) * esc for tc in tcs])
        alto = hcara * esc
        planos[nombre] = {"escala": esc, "cara": {"x": round(float(np.median(fx))), "y": round(float(np.median(fy))),
                          "alto": round(alto), "alto_frac": round(alto / H, 3),
                          "barbilla": round(float(np.median(fy) + alto / 2))},
                          "cara_x_rango": [round(float(np.percentile(fx, 2))), round(float(np.percentile(fx, 98)))]}
        print(f"plano {nombre}: x{esc}, cara {alto:.0f} px ({alto / H:.1%} del alto), centro y {np.median(fy):.0f}, "
              f"x de la cara {planos[nombre]['cara_x_rango']} (cuadro 0-1080)")
    enc = {"dur": tot, "cortes_toma": [round(o, 3) for o, a, b in P[1:]],
           "crudo": {"w": sw, "h": shh, "fps": fps_src, "arranque_audio": round(arr, 4), "giro": giro},
           "techo": TECHO, "ws": planos["ws"], "cu": planos["cu"], "cara": planos["ws"]["cara"]}
    json.dump(enc, open(C / "encuadre.json", "w"), indent=1)

    # --- componer los dos planos en una sola pasada del crudo
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(crudo), "-vf", giro, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    encs = {nm: subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                  "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *(["-vf", COLOR] if COLOR else []),
                                  "-c:v", "h264_videotoolbox", "-q:v", "90",
                                  "-pix_fmt", "yuv420p", "-g", "15", "-color_primaries", "bt709", "-color_trc", "bt709",
                                  "-colorspace", "bt709", str(MEDIA / f"camara_{nm}.mp4")], stdin=subprocess.PIPE)
            for nm in pista}
    tam = sw * shh * 3
    k = escritos = 0
    while escritos < N:
        buf = dec.stdout.read(tam)
        if len(buf) < tam:
            break
        if k in necesarios:
            f = np.frombuffer(buf, np.uint8).reshape(shh, sw, 3)
            for n in necesarios[k]:
                tc = tcs[n]
                for nm, (esc, X0, Y0) in pista.items():
                    M = np.float32([[esc, 0, -esc * en(tc, X0)], [0, esc, -esc * en(tc, Y0)]])
                    encs[nm].stdin.write(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4,
                                                        borderMode=cv2.BORDER_REPLICATE).tobytes())
                escritos += 1
                if escritos % max(1, N // 10) == 0:
                    print(f"  cámara {100 * escritos // N} %", flush=True)
        k += 1
    dec.stdout.close(); dec.terminate()
    for e in encs.values():
        e.stdin.close(); e.wait()
    print(f"camara_ws.mp4 y camara_cu.mp4: {escritos} de {N} cuadros ({tot:.2f} s)")
    if escritos < N:
        sys.exit("Faltaron cuadros: el crudo terminó antes que el mapa")

    # --- audio del motor y palabras
    shutil.copy(T / "tmp/voz.wav", C / "voz.wav")
    if (T / "tmp/musica_bus.wav").exists():
        shutil.copy(T / "tmp/musica_bus.wav", C / "musica_bus.wav")
    if "--groq" in sys.argv:
        B0.palabras(C, T)
        return
    Hs = json.load(open(T / "tmp/palabras_salida.json"))
    vz, sr = sf.read(C / "voz.wav")
    e = B0.energia_db(vz, sr)
    umbral = np.percentile(e[e > -90], 50) - 20
    out = []
    for w in Hs:
        t = w["t"]
        i = int(t / 0.01)
        if i < len(e) and e[i] < umbral:              # arranca en silencio: al ataque (hasta 0,35 s)
            j = i
            while j < min(len(e), i + 35) and e[j] < umbral:
                j += 1
            if j < min(len(e), i + 35):
                t = j * 0.01
        out.append({"w": w["w"], "t": round(t, 3), "t_heras": w["t"]})
    json.dump(out, open(C / "palabras.json", "w"), ensure_ascii=False, indent=0)
    (C / "palabras.txt").write_text("\n".join(f"{k:4d}  {w['t']:6.2f}  {w['w']}" for k, w in enumerate(out)) + "\n")
    print(f"{len(out)} palabras (motor de Heras, arranque al ataque) -> palabras.json / palabras.txt")


if __name__ == "__main__":
    main()
