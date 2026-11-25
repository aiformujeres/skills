#!/usr/bin/env python3
"""Audio de un tramo de la v2 (o del video entero): voz + música de la v1 (13,5 dB bajo la voz, muda antes de
musica_desde: gancho sin música, entra con fundido de 12 cuadros) + un efecto por evento, con el pico del efecto en su
cuadro, todo a -14 LUFS / -1,5 dBTP (loudnorm dos pasadas, lineal). Une con el video mudo.
uso: ~/.local/share/demucs-venv/bin/python scripts/v2_mezcla_tramo.py <mudo.mp4> <sonido.json> <salida.mp4>
sonido.json: {"f0": 204, "dur": 260, "eventos": [[244, "whoosh_rapido", -12], ...]}  cuadros GLOBALES (base 24, desde 0);
  opcional "musica_desde" (por defecto 137 = 5,71 s, "déjame hacerlos yo por ti"). Para el video entero: f0 0, dur 1210.
También acepta el .tramo.json de src/v2/comunes ({"f0","dur","global","t","efectos"}): es lo que usan los tramos.
Diferencia con v2_mezcla.py: respeta el gancho sin música (musica_desde) y sirve para el video entero.
Vuelta 8: con "nivel": "voz" en el json, el dB de cada evento es el nivel del efecto CONTRA LA VOZ (RMS del efecto de
50 ms antes a 250 ms después de su pico, contra la mediana de la voz en ventanas de 400 ms), con tope TOPE_VOZ: sin el
+3 a los chicos ni el tope fijo de -7. Sin "nivel" sigue igual que antes (dB = pico del efecto en dBFS).
Normalización: ganancia lineal a -14 LUFS; si el pico pasa de -1,5 dBTP, un limitador solo en esos picos (antes el
loudnorm caía a modo dinámico y aplastaba los golpes).
Opcional: 4.º argumento = carpeta donde guardar voz.wav, mus.wav, fx.wav y colocados.json (para medir contra la voz).
Vuelta 9: además guarda solos.npz (cada efecto aislado, en el orden de colocados) y el tono varía solo en los chicos por
nombre (clic, pop, tecleo...), no en las tildes ni en los whoosh que ahora van a -18/-22.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

P = Path(__file__).resolve().parent.parent
PUB = P / "public"
SR, FPS = 48000, 24
TOPE_VOZ = -5.0  # vuelta 8: ningún efecto pasa de 5 dB bajo la voz (el boom va a -8)
MED = json.load(open(P / "src" / "sonido_medidas.json"))["sfx"]
# vuelta 10: efectos largos de textura (el sonido de una acción mientras dura) que no se alinean por el pico: arrancan en su
# cuadro y se cortan a `s` segundos con fundido de salida de 4 cuadros. El tecleo (4,5 s, pico en 3,6 s) alineado por el
# pico sonaba desde 0,08 s y tapaba todo el gancho (critica_final48_v9). Los demás efectos siguen por el pico, sin cambios.
DESDE_INICIO = {"tecleo_celular": 1.0}
FUNDIDO_SALIDA = 4  # cuadros de 24


def leer(path, t0=0.0, dur=None):
    x, sr = sf.read(str(path), always_2d=True, dtype="float32")
    if sr != SR:
        raise SystemExit(f"{path}: {sr} Hz")
    x = x.mean(1) if x.shape[1] > 1 else x[:, 0]
    a = int(round(t0 * SR))
    return x[a:] if dur is None else x[a:a + int(round(dur * SR))]


def rms_voz(x):
    w = int(0.4 * SR)
    v = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)])
    return np.median(v[v > 10 ** (-40 / 20)])


def main():
    mudo, son, salida = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
    stems = Path(sys.argv[4]) if len(sys.argv) > 4 else None
    REL = son.get("nivel") == "voz"  # vuelta 8: dB contra la voz
    F0, DUR = son["f0"], son["dur"]
    if "efectos" in son:  # formato .tramo.json de src/v2/comunes (lo resuelve v2_mezcla.eventos: locales)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from v2_mezcla import eventos
        EVENTOS = eventos(son)
    else:
        EVENTOS = [(c - F0, n, db) for c, n, db in son["eventos"]]
    t0, d = F0 / FPS, DUR / FPS
    N = int(round(d * SR))
    voz = np.zeros(N, np.float32)
    v = leer(PUB / "base24" / "voz.wav", t0, d)
    voz[:len(v)] = v
    mus = np.zeros(N, np.float32)
    m = leer(PUB / "base24" / "musica" / "musica_v4.wav", t0, d)
    mus[:len(m)] = m
    VMED = rms_voz(voz)
    if np.abs(mus).max() > 0:
        mus *= rms_voz(voz) / (np.sqrt(np.mean(mus ** 2)) + 1e-9) * 10 ** (-15.5 / 20)  # 15,5 LU bajo la voz (Leandro: 12-16)
    # gancho sin música: muda hasta musica_desde y entra con fundido de 12 cuadros
    md = int(round((son.get("musica_desde", 137) - F0) / FPS * SR))
    fd = int(round(12 / FPS * SR))
    env = np.clip((np.arange(N) - md) / fd, 0, 1).astype(np.float32)
    mus *= env
    # placa final (crítico v5): la música baja `musica_baja` = [cuadro global, dB] en 6 cuadros para que el boom se despegue
    if "musica_baja" in son:
        cb, dbb = son["musica_baja"]
        ib, rb = int(round((cb - F0) / FPS * SR)), int(round(6 / FPS * SR))
        mus *= 10 ** (np.clip((np.arange(N) - ib) / rb, 0, 1) * dbb / 20).astype(np.float32)
    # la música se aparta en cada efecto (crítico 19-38: 19 de 43 efectos quedaban bajo la música):
    # -6 dB en los golpes, -3 dB en los chicos, de 30 ms antes a 250 ms después, con rampas de 40 ms
    duck = np.zeros(N, np.float32)
    rampa = int(0.04 * SR)
    for c, nombre, db in EVENTOS:
        prof = 6.0 if db > (-18 if REL else -16) else 3.0
        a0, a1 = int((c / FPS - 0.03) * SR), int((c / FPS + 0.25) * SR)
        seg = np.zeros(max(0, a1 - a0 + 2 * rampa), np.float32) + prof
        seg[:rampa] *= np.linspace(0, 1, rampa); seg[-rampa:] *= np.linspace(1, 0, rampa)
        i0 = a0 - rampa
        lo, hi = max(0, i0), min(N, i0 + len(seg))
        if hi > lo:
            duck[lo:hi] = np.maximum(duck[lo:hi], seg[lo - i0:hi - i0])
    mus *= 10 ** (-duck / 20)
    fx = np.zeros(N, np.float32)
    # sonidos chicos por acción (pico <= -16 dB): cada repetición del mismo efecto cambia de tono (lección de Gael E5)
    TONOS = [0, 2, -1.5, 3, -2.5, 1, -3, 1.5]
    veces, colocados, solos = {}, [], []  # solos: cada efecto aislado (para medirlo solo, vuelta 9)
    for c, nombre, db in EVENTOS:
        if nombre not in MED:
            raise SystemExit(f"efecto desconocido: {nombre} (ver src/sonido_medidas.json)")
        if REL:  # dB contra la voz; nada por encima de TOPE_VOZ
            db = min(db, TOPE_VOZ)
            # vuelta 9: tildes (-18) y whoosh (-19/-22) bajaron al nivel de los chicos: el tono varía solo en los chicos de verdad
            chico = db <= -18 and not nombre.startswith(("nota_", "whoosh_", "impacto_", "sub_", "ding_", "brillo_whoosh"))
        else:
            db = min(min(db + 3.0, -16.0) if db <= -16 else db, -7.0)  # chicos +3 dB (se perdían bajo la música) sin pasar a golpe; nada por encima de -7
            chico = db <= -16
        k = veces.get(nombre, 0)
        veces[nombre] = k + 1
        st = TONOS[k % len(TONOS)] if chico else 0
        tono = ["-af", f"asetrate={SR}*{2 ** (st / 12):.5f},aresample={SR}"] if st else []
        tmp = Path(tempfile.mkdtemp()) / "e.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(PUB / "sfx" / f"{nombre}.mp3"), "-ac", "1", "-ar", str(SR), *tono, str(tmp)], check=True)
        e = leer(tmp)
        desde_inicio = nombre in DESDE_INICIO
        if desde_inicio:
            e = e[:int(DESDE_INICIO[nombre] * SR)].copy()
            nf = min(len(e), int(FUNDIDO_SALIDA / FPS * SR))
            e[-nf:] *= np.linspace(1, 0, nf, dtype=np.float32)
        if REL:
            pk = int(np.argmax(np.abs(e)))
            ven = e[max(0, pk - int(0.05 * SR)):pk + int(0.25 * SR)]
            e *= VMED * 10 ** (db / 20) / (np.sqrt(np.sum(ven ** 2) / int(0.3 * SR)) + 1e-12)  # siempre 300 ms (los clics duran menos)
            ini = int(round(c / FPS * SR)) - (0 if desde_inicio else pk)
        else:
            e *= 10 ** ((db - MED[nombre]["pico_db"]) / 20)
            ini = int(round((c / FPS - (0 if desde_inicio else MED[nombre]["pico_s"])) * SR))
        colocados.append([c + F0, nombre, db, st])
        a, b = max(0, ini), min(N, ini + len(e))
        if b > a:
            fx[a:b] += e[a - ini:b - ini]
        solos.append((a, e[a - ini:b - ini].copy() if b > a else np.zeros(0, np.float32)))
    mez = voz + mus + fx
    fade = int(0.01 * SR)
    mez[:fade] *= np.linspace(0, 1, fade)
    mez[-fade:] *= np.linspace(1, 0, fade)
    tmpd = Path(tempfile.mkdtemp())
    sf.write(tmpd / "m.wav", mez, SR)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmpd / "m.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.findall(r"\{[^{}]+\}", r)[-1])
    # ganancia lineal a -14 LUFS (no loudnorm dinámico: aplastaba los picos y rompía la jerarquía contra la voz)
    g = -14.0 - float(j["input_i"])
    limita = float(j["input_tp"]) + g > -1.5
    af = f"volume={g:.2f}dB" + (",alimiter=limit=0.79:attack=1:release=60:level=disabled" if limita else "") + ",aresample=48000"
    print(f"normalización: {g:+.2f} dB lineal" + (f"; limitador en los picos (pico previsto {float(j['input_tp']) + g:+.1f} dBTP)" if limita else ""))
    if stems:
        stems.mkdir(parents=True, exist_ok=True)
        for nom, x in (("voz", voz), ("mus", mus), ("fx", fx)):
            sf.write(stems / f"{nom}.wav", x * 10 ** (g / 20), SR)
        np.savez_compressed(stems / "solos.npz", ini=np.array([a for a, _ in solos]),
                            **{f"e{i}": x * 10 ** (g / 20) for i, (_, x) in enumerate(solos)})
        json.dump({"f0": F0, "rel": REL, "vmed_db": round(20 * np.log10(VMED), 2), "ganancia_db": round(g, 2),
                   "eventos": colocados}, open(stems / "colocados.json", "w"), indent=1)
    for vuelta in range(5):  # el limitador come algo de sonoridad (los picos son de la voz): se corrige la ganancia
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mudo, "-i", str(tmpd / "m.wav"), "-af", af, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", salida], check=True)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", salida, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]
        tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]
        if not limita or abs(float(i) + 14) <= 0.1:
            break
        g += 1.6 * (-14.0 - float(i))  # el limitador se come ~40 % de cada subida
        af = f"volume={g:.2f}dB,alimiter=limit=0.79:attack=1:release=60:level=disabled,aresample=48000"
        print(f"  corrijo ganancia a {g:+.2f} dB ({i} LUFS)")
    print(f"{salida}: {i} LUFS, pico {tp} dBTP, medido antes {j['input_i']} LUFS")


if __name__ == "__main__":
    main()
