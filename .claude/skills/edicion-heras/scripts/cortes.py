#!/usr/bin/env python3
"""Control de cortes obligatorio (08/10/26, regla de Leandro: "los cortes tienen que ser perfectos; si queda mal, no lo
pongas"). Audita TODOS los cortes de voz del motor de Heras con ~/Claude-bases/kit-cortes/chequear_cortes.py (LEEME.md)
en el modo bueno: --cortes + --piezas + --voz + --texto + --fuente. Sirve para edicion-heras, edicion-tiago y
edicion-inmenta (las tres cortan con este motor).

uso:  ~/.local/share/demucs-venv/bin/python ~/.claude/skills/edicion-heras/scripts/cortes.py [VIDEO.mp4] \
          [--motor CARPETA_DEL_MOTOR] [--salida DIR] [--antes S] [--piezas p.json] [--voz v.wav] [--texto t.json] [--crudo c.mov]

- --motor (por defecto, la carpeta actual): la del motor de Heras, con tmp/piezas.json (o salida/cortes.txt),
  tmp/voz.wav, tmp/palabras_salida.json, spec.py (CRUDO) y crudo/.
- --antes: segundos del video antes de la voz del motor (la entrada de intro.py: 1,2). Si no se da, se mide
  correlacionando la voz con el audio del video, y se avisa.
- Sin VIDEO: audita solo el audio, recién cortado (después de heras.py --solo-audio, antes de renderizar), sobre un
  video negro con la voz. Sirve para arreglar antes del render; las hojas de pares no sirven: repetir con el video.
- Las piezas que terminan después del final del video no se auditan (muestras parciales).
- Salida: <salida>/informe.md, pares_N.jpg, audio_N.jpg, cortes.json (por defecto <motor>/salida/cortes_control/).
Código de salida 1 si hay algún ❌: NO se entrega. Con 🟡, mirar la hoja de pares y la de audio y decidir.
"""
import argparse, json, re, subprocess, sys, unicodedata
from pathlib import Path

import numpy as np

KIT = Path.home() / "Claude-bases/kit-cortes/chequear_cortes.py"
SR = 48000
PAD = 3.0   # crudo a cada lado de cada pieza en la fuente (la herramienta mira 2,5 s + 0,4)


def audio(p, ini=None, dur=None, sr=SR, mapa=True):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if ini is not None:
        cmd += ["-ss", f"{max(0.0, ini):.4f}", "-t", f"{dur:.4f}"]
    cmd += ["-i", str(p)] + (["-map", "0:a:0"] if mapa else []) + ["-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def duracion(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


def inicio_audio(p):
    """Segundos entre el arranque del archivo y el del audio (el motor lee el audio desde su primera muestra)."""
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time:stream=codec_type,start_time",
                                   "-of", "json", str(p)], capture_output=True, text=True).stdout)
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), {})
    return float(a.get("start_time", 0) or 0) - float(j.get("format", {}).get("start_time", 0) or 0)


def leer_piezas(M, dada):
    """[[o, a, b]] en segundos: o = inicio en la voz del motor; a-b = tramo del audio del crudo."""
    if dada:
        return [list(map(float, p[:3])) for p in json.load(open(dada))], f"piezas dadas ({dada})"
    pj, ct = M / "tmp/piezas.json", M / "salida/cortes.txt"
    if pj.exists() and (not ct.exists() or pj.stat().st_mtime >= ct.stat().st_mtime - 5):
        return [list(map(float, p[:3])) for p in json.load(open(pj))], "tmp/piezas.json (exactas)"
    if not ct.exists():
        sys.exit(f"Faltan {pj} y {ct}: correr antes heras.py --solo-audio")
    P = [[float(x) for x in m.groups()] for m in (re.match(r"\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)", l)
                                                  for l in ct.read_text().splitlines()) if m]
    # cortes.txt redondea a 0,01 s: el borde exacto es el fundido de 6 ms del motor en voz_cruda.wav (mínimo de la "V")
    vc = M / "tmp/voz_cruda.wav"
    if vc.exists():
        x = np.abs(audio(vc))
        tot = float(re.search(r"total\s+([\d.]+)", ct.read_text()).group(1))
        if abs(len(x) / SR - tot) < 0.05:
            env = np.convolve(x, np.ones(48) / 48, "same")
            for p in P[1:]:
                i0, i1 = int((p[0] - 0.008) * SR), int((p[0] + 0.008) * SR)
                if 0 < i0 < i1 < len(env):
                    p[0] = (i0 + int(np.argmin(env[i0:i1]))) / SR
    return P, "salida/cortes.txt (redondeado a 0,01; borde afinado con voz_cruda.wav)"


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


def leer_texto(p, P):
    """[{w, t, f}] en tiempo de la voz del motor. Acepta {w,t[,f]} (palabras_salida.json) o {word,start,end}."""
    d = json.load(open(p))
    d = d.get("words", d) if isinstance(d, dict) else d
    W = []
    for x in d:
        w = x.get("w", x.get("word", "")).strip()
        t = float(x.get("t", x.get("start", 0)))
        f = x.get("f", x.get("end"))
        if norm(w):
            W.append({"w": w, "t": t, "f": None if f is None else float(f)})
    W.sort(key=lambda x: x["t"])
    fines = [o + b - a for o, a, b in P]
    for i, x in enumerate(W):
        if x["f"] is None:   # sin fin: hasta la palabra siguiente, sin pasar el fin de su pieza ni 1 s
            k = max([j for j, (o, a, b) in enumerate(P) if o <= x["t"] + 1e-6] or [0])
            sig = W[i + 1]["t"] if i + 1 < len(W) else 1e9
            x["f"] = max(x["t"] + 0.03, min(sig, fines[k], x["t"] + 1.0))
    return W


def crudo_del_spec(M):
    s = M / "spec.py"
    if s.exists():
        m = re.search(r"^CRUDO\s*=\s*['\"]([^'\"]+)['\"]", s.read_text(), re.M)
        if m and (M / m.group(1)).exists():
            return M / m.group(1)
    c = M / "crudo/crudo.mov"
    return c if c.exists() else None


def medir_antes(video, voz):
    """Segundos que la voz va corrida en el video (correlación a 8 kHz de los primeros 40 s)."""
    a, v = audio(video, sr=8000, mapa=False)[: 8000 * 45], audio(voz, sr=8000)[: 8000 * 40]
    n = 1 << int(np.ceil(np.log2(len(a) + len(v))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(v, n)), n)
    lag = int(np.argmax(c[: 8000 * 6]))   # la voz arranca entre 0 y 6 s después del video
    return lag / 8000, float(c[lag] / (np.sqrt((a ** 2).sum() * (v ** 2).sum()) + 1e-9))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?")
    ap.add_argument("--motor", default=".")
    ap.add_argument("--salida")
    ap.add_argument("--antes", type=float)
    ap.add_argument("--piezas")
    ap.add_argument("--voz")
    ap.add_argument("--texto")
    ap.add_argument("--crudo")
    ap.add_argument("--rapido", action="store_true", help="sin Whisper ni caras (solo para probar; no vale para entregar)")
    a = ap.parse_args()
    M = Path(a.motor).resolve()
    sal = Path(a.salida).resolve() if a.salida else M / "salida" / ("cortes_control" if a.video else "cortes_control_audio")
    sal.mkdir(parents=True, exist_ok=True)
    P, de_donde = leer_piezas(M, a.piezas)
    voz = Path(a.voz) if a.voz else next((p for p in (M / "tmp/voz.wav", M / "voz.wav") if p.exists()), None)
    if voz is None:
        sys.exit("Falta la voz del motor (tmp/voz.wav): pasar --voz")
    if a.video:
        video = Path(a.video).resolve()
    else:   # solo audio: video negro con la voz (las hojas de pares no sirven)
        video = sal / "negro_con_voz.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=270x480:r=30",
                        "-i", str(voz), "-map", "0:v", "-map", "1:a", "-shortest", "-c:v", "libx264", "-preset", "ultrafast",
                        "-c:a", "aac", "-b:a", "192k", str(video)], check=True)
    texto = Path(a.texto) if a.texto else next((p for p in (M / "tmp/palabras_salida.json",) if p.exists()), None)
    crudo = Path(a.crudo) if a.crudo else crudo_del_spec(M)
    dur = duracion(video)
    notas = [f"piezas: {de_donde}", f"voz: {voz}"] + ([] if a.video else ["SOLO AUDIO (video negro): repetir con el video final antes de entregar"])

    antes = a.antes
    lag, r = medir_antes(video, voz)
    if antes is None:
        antes = round(lag, 4) if lag > 0.01 else 0.0
        notas.append(f"voz corrida {lag:.3f} s en el video (correlación {r:.2f}); --antes {antes}")
    elif abs(lag - antes) > 0.02:
        notas.append(f"OJO: --antes {antes} pero la voz se mide corrida {lag:.3f} s (correlación {r:.2f})")
    vz = voz
    if antes > 0:   # la voz alineada con el video
        vz = sal / "voz_alineada.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(voz), "-af",
                        f"adelay={int(round(antes * 1000))}:all=1", str(vz)], check=True)

    # cortes: el arranque de cada pieza, salvo la primera, las piezas pegadas (misma toma sin hueco) y lo que no está en el video
    cortes, etiq, usadas = [], [], []
    for k in range(1, len(P)):
        o, a_, b_ = P[k]
        a0, b0 = P[k - 1][1], P[k - 1][2]
        if abs(a_ - b0) < 0.002 or o + antes > dur - 0.3:
            continue
        cortes.append(round(o + antes, 4))
        salto = a_ - b0
        etiq.append(f"crudo {b0:.2f}→{a_:.2f}: " + ("misma toma, pausa sacada" if 0 < salto < 1.5 else f"otra toma / salto {salto:+.1f} s"))
    if not cortes:
        sys.exit("No hay cortes para auditar en este video")
    json.dump(cortes, open(sal / "cortes_lista.json", "w"))
    json.dump(etiq, open(sal / "etiquetas.json", "w"), ensure_ascii=False)
    cmd = [sys.executable, str(KIT), str(video), "--salida", str(sal), "--cortes", str(sal / "cortes_lista.json"),
           "--voz", str(vz), "--etiquetas", str(sal / "etiquetas.json")]
    if texto:
        W = leer_texto(texto, P)
        json.dump([{"w": x["w"], "t": round(x["t"] + antes, 4), "f": round(x["f"] + antes, 4)} for x in W],
                  open(sal / "palabras_video.json", "w"), ensure_ascii=False)
        cmd += ["--texto", str(sal / "palabras_video.json")]
    else:
        notas.append("SIN --texto: no hay Whisper, no se ven palabras comidas sin silencio")

    # la fuente: cada pieza del crudo con PAD a cada lado, una detrás de otra (desfase 0, cualquier arranque de audio)
    if crudo and crudo.exists():
        ini = inicio_audio(crudo)
        partes, pz, pos = [], [], 0.0
        for o, a_, b_ in P:
            t0 = a_ - PAD + ini
            y = audio(crudo, t0, b_ - a_ + 2 * PAD + min(0.0, t0))
            y = np.concatenate([np.zeros(int(round(-min(0.0, t0) * SR)), np.float32), y])
            n = int(round((b_ - a_ + 2 * PAD) * SR))
            partes.append(np.concatenate([y, np.zeros(max(0, n - len(y)), np.float32)])[:n])
            pz.append([round(o + antes, 4), round(pos + PAD, 4), round(pos + PAD + b_ - a_, 4)])
            pos += n / SR
        import soundfile as sf
        sf.write(sal / "fuente_piezas.wav", np.concatenate(partes), SR)
        json.dump(pz, open(sal / "piezas_video.json", "w"))
        cmd += ["--fuente", str(sal / "fuente_piezas.wav"), "--piezas", str(sal / "piezas_video.json"), "--desfase", "0"]
    else:
        notas.append("SIN crudo (--fuente): lo dudoso de Whisper queda 🟡, no ❌")
    if a.rapido:
        cmd.append("--rapido"); notas.append("--rapido: sin Whisper ni caras, NO vale para entregar")

    print("\n".join("· " + x for x in notas), flush=True)
    (sal / "notas.txt").write_text("\n".join(notas) + "\n")
    r = subprocess.run(cmd, capture_output=True, text=True)
    (sal / "salida.txt").write_text(r.stdout + r.stderr)
    inf = sal / "informe.md"
    if not inf.exists():
        sys.exit(f"chequear_cortes.py falló (ver {sal / 'salida.txt'}): {r.stderr.strip().splitlines()[-1:]}")
    filas = json.load(open(sal / "cortes.json"))
    print(next((l for l in inf.read_text().splitlines() if "cortes: ✅" in l), ""))
    for m in filas:
        if m["total"] != "✅":
            por = "; ".join(m["por"] + m["txt_por"]) or "-"
            print(f"  {m['total']} {m['n']:>2} t={m['t']:.3f}  {m.get('sale', '')} | {m.get('entra', '')}  {por}")
    print(f"-> {inf}  (mirar SIEMPRE las hojas de pares: {', '.join(p.name for p in sorted(sal.glob('pares_*.jpg')))})")
    if r.returncode == 1:
        print("❌ HAY CORTES MALOS: no se entrega. Mover el borde al silencio real, usar otra toma o sacar esa parte.")
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
