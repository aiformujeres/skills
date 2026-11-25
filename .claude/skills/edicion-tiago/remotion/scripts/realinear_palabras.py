#!/usr/bin/env python3
"""Realinea el inicio de cada palabra de src/palabras.json a la voz real (base24/voz.wav).
Principal: alineación forzada del texto contra la voz (torchaudio MMS_FA, ~1,2 GB en ~/.cache/torch la primera vez;
anda con torchaudio <= 2.8). Corrige lo que Whisper corre sin pausa de por medio (prueba 2: "negocios" 16,45-16,49 y
"de" 16,49-17,09 cuando "de" se dice en 17,02-17,08; "en" 0,75 s antes; 45 de 179 palabras a > 2 cuadros). Inicio =
el de la alineación; fin = el mayor entre el de la alineación y el de Whisper (si no pisa la siguiente), mínimo
0,08-0,12 s. Números a letras ("50" -> cincuenta, "100%" -> cien por ciento); palabra sin letras: queda entre vecinas.
Respaldo si no hay torchaudio: la regla de pausas de antes (pausa >= 80 ms bajo -33 dBFS dentro de la palabra), que
NO ve palabras pegadas. Guarda src/palabras.json.antes-realinear (una vez, el de Whisper) y src/palabras_realineado.tsv.
uso: ~/.local/share/demucs-venv/bin/python scripts/realinear_palabras.py
"""
import json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent.parent
J, ANT = P / "src/palabras.json", P / "src/palabras.json.antes-realinear"
if not ANT.exists():
    shutil.copy(J, ANT)
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "public/base24/voz.wav"), "-ac", "1", "-ar",
                                  "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
w = json.load(open(ANT))
letras = lambda p: len(re.sub(r"[^\wñáéíóú%]", "", p["word"].lower()))
U = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete "
     "dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete "
     "veintiocho veintinueve").split()
D = dict(zip(range(3, 10), "treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()))
C = dict(zip(range(1, 10), ("ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos "
                            "ochocientos novecientos").split()))


def num(n):
    if n < 30: return U[n]
    if n < 100: return D[n // 10] + ("" if n % 10 == 0 else " y " + U[n % 10])
    if n == 100: return "cien"
    if n < 1000: return C[n // 100] + ("" if n % 100 == 0 else " " + num(n % 100))
    if n < 10 ** 6: return ("mil" if n // 1000 == 1 else num(n // 1000) + " mil") + ("" if n % 1000 == 0 else " " + num(n % 1000))
    return ""


def norm(s):
    s = re.sub(r"\d+", lambda m: " " + num(int(m.group())) + " ", s.lower().replace("%", " por ciento "))
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z' ]", "", s).split()


def forzada():
    import torch, torchaudio
    b = torchaudio.pipelines.MMS_FA
    m, tok, al = b.get_model(with_star=False), b.get_tokenizer(), b.get_aligner()
    with torch.inference_mode():
        em, _ = m(torch.from_numpy(x)[None])
    partes = [norm(p["word"]) for p in w]
    spans = al(em[0], tok([t for ps in partes for t in ps]))
    r, k, out = x.shape[0] / em.shape[1] / 16000, 0, []
    for ps in partes:
        sp = spans[k:k + len(ps)]
        k += len(ps)
        out.append((round(sp[0][0].start * r, 2), round(sp[-1][-1].end * r, 2)) if sp else None)
    return out


def por_pausas():
    fr = np.lib.stride_tricks.sliding_window_view(x, 320)[::160]
    q = 10 * np.log10((fr.astype(np.float64) ** 2).mean(1) + 1e-12) < -33.0
    pausas, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]:
            j += 1
        if q[i] and j - i >= 8:
            pausas.append((i / 100, j / 100))
        i = j
    out = []
    for p in w:
        s = p["start"]
        for a, b in pausas:
            if a < p["end"] and b > s and b < p["end"] + 0.15:
                antes = max(0.0, a - s)
                if a <= s or antes < 0.08 or antes > 0.15 + 0.07 * letras(p):
                    s = b
        out.append((s, p["end"]))
    return out


try:
    al, modo = forzada(), "alineación forzada (MMS)"
except Exception as ex:
    al, modo = por_pausas(), f"pausas (sin alineación forzada: {type(ex).__name__}: {ex})"
ini = [a[0] if a else None for a in al]
for k in range(len(w)):  # palabra sin letras: entre sus vecinas
    if ini[k] is None:
        prev = max([ini[j] for j in range(k) if ini[j] is not None], default=0.0)
        ini[k] = round(max(w[k]["start"], prev), 2)
filas, empuje = [], 0.0
for k, p in enumerate(w):
    s0, e0 = p["start"], p["end"]
    s = round(max(ini[k], empuje), 2)
    md = 0.08 if letras(p) <= 2 else 0.12
    nx = ini[k + 1] if k + 1 < len(w) else 1e9
    ea = al[k][1] if al[k] else e0
    e = max(ea, e0 if e0 <= nx else ea)
    e = round(e if e >= s + md else max(min(s + md, nx), s + 0.04), 2)
    empuje = round(s + 0.04, 2) if nx < s + 0.04 else 0.0
    p["start"], p["end"] = s, max(e, empuje)
    if (p["start"], p["end"]) != (s0, e0):
        filas.append(f"{k}\t{p['word']}\t{s0}\t{e0}\t{p['start']}\t{p['end']}\t{p['start'] - s0:+.2f}")
json.dump(w, open(J, "w"), ensure_ascii=False)
(P / "src/palabras_realineado.tsv").write_text("i\tpalabra\tinicio_antes\tfin_antes\tinicio\tfin\tcorrido_s\n" + "\n".join(filas) + "\n")
lejos = sum(1 for f in filas if abs(float(f.split("\t")[-1])) > 2 / 24)
print(f"{modo}: {len(filas)} palabras cambiadas de {len(w)}; {lejos} corridas > 2 cuadros", file=sys.stderr)
