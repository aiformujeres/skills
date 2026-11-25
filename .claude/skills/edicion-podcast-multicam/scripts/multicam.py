#!/usr/bin/env python3
"""edicion-podcast-multicam: corte, hablantes y cámara multicámara hecha con recortes digitales de UN plano 4K.

uso (PY=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-podcast-multicam/scripts):
  $PY $S/multicam.py cortar <T> --spec SPEC.json --clip N --musica TEMA [--fuente CRUDO_4K] [--desde S] [--placa 2.5]
                                [--mover "a:ENTRADA=NUEVA,b:SALIDA=NUEVA"]   (retoque de bordes que kit-cortes marca ❌)
                                [--fundido "a:ENTRADA=0.03,b:SALIDA=0.04"]   (fundido cúbico largo en un borde pegado)
  $PY $S/multicam.py hablantes <T>          quién habla en cada momento (Vision, boca que se mueve) -> hablantes.json
  $PY $S/multicam.py camara <T>             camara.mp4 1080x1920 desde planos.json (lo escribe plan.py), con el color
                                            de estilo.json "color" + <C>/color.json (corrección por cámara del 4K)

Por qué no el paso 2-3 de la base (heras.py + casaubon/base.py):
- heras.py arma el corte desde un guion (BLOQUES) y base.py sigue a UNA persona con un solo encuadre; un podcast de
  varias personas ya tiene sus piezas elegidas y verificadas (spec de clipear-podcast) y necesita varios encuadres.
- base.py decodifica el crudo desde el cuadro 0: con el Podcast 28 (59 min de 4K) tarda una eternidad. Acá cada plano
  se decodifica con -ss en el tramo justo.
Deja los mismos archivos que la base espera (comun.cortes y render.sh): <T>/salida/cortes.txt, <T>/tmp/voz_cruda.wav,
<T>/crudo/crudo.mov (enlace al 4K) y en <T>/podcast-multicam/: voz.wav, musica_bus.wav, palabras.json, encuadre.json.

Corte: clipear-podcast/scripts/cortes.py plan (verificar + apretar: pausas > 0,35 s quedan en 0,13 s; la pieza con
"apretar": false las respeta). Un tramo de menos de MIN_TRAMO s entre dos uniones no se puede tapar con un cambio de
plano (3 cortes en 0,7 s se rechazó): se devuelve la pausa más corta que lo separa.
Video y voz del mismo mapa: el cuadro n de salida sale del crudo en a + (n/fps - o) de su tramo (memoria
`video-y-voz-del-mismo-mapa`); con el crudo a 23,976 y la salida a 23,976 son cuadros seguidos del crudo.
"""
from __future__ import annotations

import json, math, os, re, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

CASA = Path.home()
sys.path.insert(0, str(CASA / ".claude/skills/analizar-edicion/base"))
sys.path.insert(0, str(CASA / ".claude/skills/clipear-podcast/scripts"))
sys.path.insert(0, str(CASA / "Claude-bases/musica-sin-copyright"))
import comun as B  # noqa: E402

SK = Path(__file__).resolve().parent.parent
EST = json.load(open(SK / "estilo.json"))
SR = 48000
W, H = 1080, 1920
MIN_TRAMO = 1.0          # s: tramo mínimo entre dos uniones (cada unión lleva cambio de plano)
CARPETA = "podcast-multicam"


def arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def fps_de(p):
    n, d = B.info(p)["r_frame_rate"].split("/")
    return float(n) / float(d), (int(n), int(d))


# ---------------------------------------------------------------- cortar
def _juntar_cortos(subs, pausas_ok):
    """subs: [(a, b, pieza)]. Si un tramo dura menos de MIN_TRAMO y está pegado (misma pieza) a otro, se devuelve la
    pausa más corta que lo separa (se unen los dos tramos)."""
    cambio = True
    while cambio:
        cambio = False
        for i, (a, b, p) in enumerate(subs):
            if b - a >= MIN_TRAMO:
                continue
            cand = []
            if i > 0 and subs[i - 1][2] == p:
                cand.append((a - subs[i - 1][1], i - 1))
            if i + 1 < len(subs) and subs[i + 1][2] == p:
                cand.append((subs[i + 1][0] - b, i))
            if not cand:
                continue
            _, j = min(cand)
            subs[j:j + 2] = [(subs[j][0], subs[j + 1][1], p)]
            pausas_ok.append(round(subs[j][0], 3))
            cambio = True
            break
    return subs


def cortar(T: Path):
    import cortes as K
    import musica as MU
    spec = K.cargar_spec(arg("--spec"))
    n = int(arg("--clip"))
    clip = next(c for c in spec["clips"] if c["n"] == n)
    fuente = Path(arg("--fuente", spec["fuente"])).expanduser().resolve()
    placa = float(arg("--placa", EST["placa"]["dur_s"]))
    C = T / CARPETA
    for d in (T / "crudo", T / "salida", T / "tmp", C):
        d.mkdir(parents=True, exist_ok=True)
    cr = T / "crudo/crudo.mov"
    if cr.is_symlink() or cr.exists():
        cr.unlink()
    cr.symlink_to(fuente)
    pz = K.plan(spec, clip, verificar=True, apretar=True)
    W_ = K.palabras(spec["palabras"])
    subs = [(x, y, p["i"]) for p in pz for x, y in p["sub"]]
    devueltas = []
    subs = _juntar_cortos(subs, devueltas)
    # --mover "a:3149.395=3149.378,b:3222.93=3222.805": retoque a mano de un borde (a = entrada, b = salida de tramo)
    # cuando kit-cortes marca ❌ (ataque comido, cola de otra palabra, palabra que Whisper no oye). Se mira la energía
    # de la fuente cada 2,5 ms y se corta en el mínimo entre las dos palabras.
    for m in filter(None, (arg("--mover") or "").split(",")):
        lado, de_a = m.split(":"); de, a_ = (float(x) for x in de_a.split("="))
        k = 0 if lado == "a" else 1
        hit = [i for i, s in enumerate(subs) if abs(s[k] - de) < 0.003]
        if not hit:
            sys.exit(f"--mover {m}: no hay tramo con {'entrada' if k == 0 else 'salida'} {de}")
        for i in hit:
            s = list(subs[i]); s[k] = a_; subs[i] = tuple(s)
    # línea de tiempo de salida
    filas, t = [], 0.0
    for a, b, p in subs:
        filas.append({"o": round(t, 4), "a": a, "b": b, "pieza": p})
        t += b - a
    voz_total = t
    total = voz_total + placa
    lin = [f"{f['o']:9.3f}  crudo {f['a']:.3f}- {f['b']:.3f} ({f['b'] - f['a']:.3f})" for f in filas]
    (T / "salida/cortes.txt").write_text("\n".join(lin) + f"\ntotal {voz_total:.3f}\n")
    # voz por muestra (fundido de 6 ms en cada borde, como franja), sin procesar: tmp/voz_cruda.wav
    voz = np.zeros(int(round(voz_total * SR)) + 1)
    fz = int(0.006 * SR)
    for f in filas:
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{f['a']:.4f}", "-i", str(fuente), "-t",
                            f"{f['b'] - f['a']:.4f}", "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                           capture_output=True, check=True)
        x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
        m = int(round((f["b"] - f["a"]) * SR))
        x = x[:m] if len(x) >= m else np.concatenate([x, np.zeros(m - len(x))])
        x[:fz] *= np.linspace(0, 1, fz); x[-fz:] *= np.linspace(1, 0, fz)
        # --fundido "a:ENTRADA=S,b:SALIDA=S": fundido cúbico más largo en ese borde. Para cuando dos palabras van pegadas
        # en la fuente (sin silencio entre "que" y "la") y kit-cortes marca ataque comido o voz en el borde: el fundido
        # se come el resto de la otra palabra y deja ~20 ms de aire antes de la voz.
        for m in filter(None, (arg("--fundido") or "").split(",")):
            lado, de_s = m.split(":"); de, s_ = (float(v) for v in de_s.split("="))
            nf = int(s_ * SR)
            if lado == "a" and abs(f["a"] - de) < 0.003:
                x[:nf] *= np.linspace(0, 1, nf) ** 3
            if lado == "b" and abs(f["b"] - de) < 0.003:
                x[-nf:] *= np.linspace(1, 0, nf) ** 3
        o = int(round(f["o"] * SR)); voz[o:o + len(x)] += x[: len(voz) - o]
    voz = voz[: int(round(voz_total * SR))]
    sf.write(T / "tmp/voz_cruda.wav", voz, SR, subtype="FLOAT")
    con_placa = np.concatenate([voz, np.zeros(int(round(placa * SR)))])
    sf.write(T / "tmp/voz_con_placa.wav", con_placa, SR, subtype="FLOAT")
    B.voz(T / "tmp/voz_con_placa.wav", C / "voz.wav")
    v, _ = sf.read(C / "voz.wav", always_2d=True)
    n_tot = int(round(total * SR))
    v = v[:n_tot] if len(v) >= n_tot else np.concatenate([v, np.zeros((n_tot - len(v), v.shape[1]))])
    sf.write(C / "voz.wav", v, SR, subtype="FLOAT")
    # palabras: las de la transcripción del episodio (verificadas), llevadas a la salida por el mismo mapa
    corr = spec.get("correcciones", {})
    pal = []
    for f in filas:
        for k, w in enumerate(W_):
            c = (w["s0"] + w["e0"]) / 2
            if f["a"] - 0.03 <= c <= f["b"] + 0.03:
                t0 = f["o"] + max(0.0, w["s0"] - f["a"])
                t1 = f["o"] + min(f["b"] - f["a"], max(w["e0"] - f["a"], w["s0"] - f["a"] + 0.08))
                pal.append({"w": w["ver"], "t": round(t0, 3), "t1": round(t1, 3), "src": round(w["s0"], 3)})
    pal.sort(key=lambda x: x["t"])
    for j in range(1, len(pal)):                       # nunca antes que la anterior (Groq a veces las cruza)
        pal[j]["t"] = max(pal[j]["t"], pal[j - 1]["t"] + 0.05)
    txt = " ".join(p["w"] for p in pal)
    for mal, bien in corr.items():
        txt = re.sub(rf"(?i)(?<!\w){re.escape(mal)}(?!\w)", bien, txt)
    nuevas = txt.split(" ")
    if len(nuevas) == len(pal):                        # correcciones de una palabra (moletillas -> muletillas)
        for p, x in zip(pal, nuevas):
            p["w"] = x
    json.dump(pal, open(C / "palabras.json", "w"), ensure_ascii=False, indent=0)
    (C / "palabras.txt").write_text("\n".join(f"{k:4d} {p['t']:7.2f} {p['w']}" for k, p in enumerate(pal)) + "\n")
    # música: entra con el primer cambio de plano (fin de la primera pieza), fundido de 12 cuadros, sola en la placa
    tema = arg("--musica")
    mus = None
    if tema:
        desde = float(arg("--desde", MU.tramo_parejo(tema, total)[0]))
        teq = T / "tmp/musica_eq.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{desde:.2f}", "-i", str(MU.ruta(tema)),
                        "-af", MU.EQ_VOZ, "-ac", "2", "-ar", str(SR), "-c:a", "pcm_f32le", str(teq)], check=True)
        mu, _ = sf.read(teq, always_2d=True)
        entra = next(f["o"] for f in filas if f["pieza"] != filas[0]["pieza"])
        pista = np.zeros_like(v)
        i0 = int(entra * SR)
        nn = min(len(mu), len(v) - i0)
        pista[i0:i0 + nn] = mu[:nn]
        env = np.ones(len(v))
        fi = int(12 / 23.976 * SR)
        env[:i0] = 0; env[i0:i0 + fi] = np.linspace(0, 1, fi)
        fo = int(1.2 * SR)
        env[-fo:] = np.linspace(1, 0, fo) ** 1.5
        pista *= env[:, None]
        g = np.asarray(MU.ducking(v, len(pista)), dtype=np.float64)
        pista *= g[:, None] if g.ndim == 1 else g
        pista *= MU.nivelar(v, pista, EST["musica"]["lu_bajo_voz"])
        sf.write(C / "musica_bus.wav", pista, SR, subtype="FLOAT")
        mus = MU.medir(v, pista)
    # encuadre.json (lo leen plan.py y comun.cortes): duración, tramos, uniones
    fps, _ = fps_de(fuente)
    enc = {"dur": round(total, 4), "voz_dur": round(voz_total, 4), "placa": placa, "fps_crudo": fps,
           "crudo": str(fuente), "tramos": filas, "cortes_toma": [f["o"] for f in filas[1:]],
           "pausas_devueltas": devueltas, "cara": {"barbilla": 0}}
    json.dump(enc, open(C / "encuadre.json", "w"), indent=1)
    print(f"corte: {len(filas)} tramos, voz {voz_total:.2f} s + placa {placa:.1f} s = {total:.2f} s; "
          f"pausas devueltas (tramo < {MIN_TRAMO} s): {devueltas}")
    if mus:
        print(f"música {tema}: {mus.get('dif'):.1f} LU bajo la voz, peor 10 % {mus.get('peor10'):.1f}")
    print(f"{len(pal)} palabras -> {C / 'palabras.txt'}")


# ---------------------------------------------------------------- hablantes
def hablantes(T: Path):
    """fr-camara de edicion-franja (detectar + pistas + quien_habla con caras_boca.swift): por cada tramo de la salida,
    quién habla. Las personas se nombran por su lugar en el plano (de izquierda a derecha)."""
    sys.path.insert(0, str(CASA / ".claude/skills/edicion-franja/scripts"))
    import franja as FR
    C = T / CARPETA
    enc = json.load(open(C / "encuadre.json"))
    subs = [dict(src0=f["a"], src1=f["b"], out0=f["o"], out1=f["o"] + f["b"] - f["a"]) for f in enc["tramos"]]
    tr = T / "tmp/caras"
    tr.mkdir(parents=True, exist_ok=True)
    det = FR.detectar(subs, str(T / "crudo/crudo.mov"), tr)
    ps = FR.pistas(det)
    ts, lab = FR.quien_habla(ps, det)
    orden = sorted(range(len(ps)), key=lambda i: np.median(ps[i]["cx"]))
    nombres = EST["multicam"]["personas"]            # de izquierda a derecha en el plano
    nom = {i: nombres[k] if k < len(nombres) else f"p{k}" for k, i in enumerate(orden)}
    caras = {nom[i]: {"cx": float(np.median(p["cx"])), "cy": float(np.median(p["cy"])),
                      "w": float(np.median(p["w"])), "h": float(np.median(p["h"]))} for i, p in enumerate(ps)}
    # tiempo de la fuente -> tiempo de salida
    out = []
    for t, l in zip(ts, lab):
        f = next((s for s in subs if s["src0"] - 0.06 <= t <= s["src1"] + 0.06), None)
        if f is None or l is None:
            continue
        out.append({"t": round(f["out0"] + t - f["src0"], 3), "src": round(t, 3), "habla": nom[l]})
    # tramos seguidos de la misma persona
    seg = []
    for x in out:
        if seg and seg[-1]["habla"] == x["habla"]:
            seg[-1]["t1"] = x["t"]
        else:
            seg.append({"habla": x["habla"], "t0": x["t"], "t1": x["t"]})
    res = {"caras": caras, "puntos": out, "tramos": seg}
    json.dump(res, open(C / "hablantes.json", "w"), indent=1, ensure_ascii=False)
    for s in seg:
        print(f"  {s['t0']:6.2f}-{s['t1']:6.2f}  {s['habla']}")
    print("caras (fracción del cuadro 16:9):", json.dumps({k: {q: round(v, 3) for q, v in c.items()} for k, c in caras.items()}))


# ---------------------------------------------------------------- cámara
def camara(T: Path):
    """camara.mp4 1080x1920 a los cps del crudo desde planos.json: [{"t0", "t1", "x", "y", "h"}] en segundos de salida y
    el recorte en px del crudo 4K (x, y arriba a la izquierda; h = alto; ancho = h * 9/16). Cada plano se decodifica
    con -ss en su tramo del crudo (mismo mapa que la voz). En la placa (t > voz_dur) va el último cuadro del último plano
    general, desenfocado y oscuro (lo pinta Remotion encima: acá solo se repite el plano)."""
    C = T / CARPETA
    enc = json.load(open(C / "encuadre.json"))
    planos = json.load(open(C / "planos.json"))
    crudo = Path(enc["crudo"])
    fps, (fn, fd) = fps_de(crudo)
    N = round(enc["dur"] * fps)
    media = C / "remotion/public/media"
    media.mkdir(parents=True, exist_ok=True)
    tramos = enc["tramos"]
    # color (estilo.json color): look común + corrección por cámara del 4K (color.json del video, en s del crudo)
    cj = json.load(open(C / "color.json")) if (C / "color.json").exists() else {}
    look = cj.get("look", EST.get("color", {}).get("look", ""))   # color.json puede pisar el look ("" = sin look)
    ccam = cj.get("camaras", [])

    def color_de(s):
        cam = next((c["vf"] for c in ccam if c["desde"] <= s < c["hasta"]), "")
        return ",".join(x for x in (cam, look) if x)

    def fuente_de(n):
        t = n / fps
        f = max((f for f in tramos if f["o"] <= t + 1e-6), key=lambda f: f["o"])
        return f["a"] + (t - f["o"]), f

    # bloques: cuadros seguidos con el mismo plano y el mismo tramo del crudo
    bloques = []
    for n in range(N):
        t = n / fps
        p = next((k for k, q in enumerate(planos) if q["t0"] - 1e-6 <= t < q["t1"] - 1e-6), len(planos) - 1)
        if t >= enc["voz_dur"]:
            ts, f = enc["voz_dur"] - 1 / fps, tramos[-1]
            ts = f["b"] - 1 / fps
        else:
            ts, f = fuente_de(n)
        k = int(round(ts * fps))
        if bloques and bloques[-1]["p"] == p and bloques[-1]["tramo"] == id(f) and t < enc["voz_dur"] \
                and k == bloques[-1]["k0"] + bloques[-1]["n"]:
            bloques[-1]["n"] += 1
        elif bloques and t >= enc["voz_dur"] and bloques[-1].get("quieto"):
            bloques[-1]["n"] += 1
        else:
            bloques.append({"p": p, "tramo": id(f), "k0": k, "n": 1, "quieto": t >= enc["voz_dur"]})
    enc_p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p",
                              "-s", f"{W}x{H}", "-r", f"{fn}/{fd}", "-i", "-", *B.ETIQ[:0], "-c:v", "h264_videotoolbox",
                              "-q:v", "90", "-pix_fmt", "yuv420p", "-g", "12", "-color_range", "tv",
                              "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                              str(media / "camara.mp4")], stdin=subprocess.PIPE)
    tam = W * H * 3 // 2
    escritos = 0
    for b in bloques:
        q = planos[b["p"]]
        h = int(round(q["h"] / 2) * 2); w = int(round(h * 9 / 16 / 2) * 2)
        x, y = int(round(q["x"] / 2) * 2), int(round(q["y"] / 2) * 2)
        col = color_de(b["k0"] / fps)
        vf = f"crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos" + (f",format=yuv420p,{col}" if col else "") + ",format=yuv420p"
        nleer = 1 if b["quieto"] else b["n"]
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{b['k0'] / fps:.5f}", "-i", str(crudo),
                            "-frames:v", str(nleer), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                           capture_output=True, check=True)
        datos = r.stdout
        got = len(datos) // tam
        if got < nleer:
            datos += datos[-tam:] * (nleer - got)     # el crudo dio 1-2 cuadros menos: repetir el último
        if b["quieto"]:
            datos = datos[:tam] * b["n"]
        enc_p.stdin.write(datos[: tam * b["n"]])
        escritos += b["n"]
        print(f"  plano {b['p']:2d} {b['n']:4d} cuadros (crudo cuadro {b['k0']}){' color' if col else ''}", flush=True)
    enc_p.stdin.close(); enc_p.wait()
    print(f"camara.mp4: {escritos} de {N} cuadros, {len(bloques)} bloques, {fn}/{fd} cps")
    if escritos != N:
        sys.exit("faltan cuadros")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    T = Path(sys.argv[2]).expanduser().resolve()
    {"cortar": cortar, "hablantes": hablantes, "camara": camara}[sys.argv[1]](T)
