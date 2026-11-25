#!/usr/bin/env python3
"""Busca en el audio YA CORTADO lo que se dice dos veces seguido (se corrigió: queda solo la última toma).
Whisper sobre el crudo entero suele borrar la repetición ("cómo puedes... cómo puedes" sale una vez), así que se
vuelve a transcribir tmp/voz.wav en tramos cortos (3 s, uno cada 1,5 s, sin texto previo; con 8 s se escapaban
"si querés, si querés" y "cómo podés, cómo podés", Leandro 19/10/26) y se buscan:
  - la misma palabra de contenido dos veces pegada ("como como"),
  - el mismo grupo de 2 o más palabras repetido dentro de 6 s ("cómo puedes ... cómo puedes").
Regla (Leandro 19/10/26): si lo dice dos veces seguido es porque se equivocó; nunca dejar las dos.
Sale con 1 si encuentra algo: se saca la PRIMERA toma (en plan.json "sacar", tiempos del crudo) y se corta de nuevo.
uso: python3 repeticiones.py <T> [--wav otro.wav]   (tiempos del audio cortado = tiempos del video final)"""
import re, subprocess, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
import transcripcion_comun as TC  # noqa: E402

VENT, PASO, LEJOS = 3.0, 1.5, 4.0
CHICAS = set("a e o y u de la el lo los las un una en que no se me te le es por con para del al ya si mi tu su "
             "eh este esta esto como".split())   # "como" sola no cuenta; "cómo puedes" sí (grupo de 2)


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-zñ0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def palabras(wav):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                               capture_output=True, text=True).stdout)
    inis = []
    t = 0.0
    while t < dur - 0.5:
        inis.append(t); t += PASO
    res = TC.transcribir_lote([(Path(wav), t, min(VENT, dur - t)) for t in inis], idioma="es", prompt=None)
    # Se juntan TODAS las palabras de todos los tramos (sin quedarse con la zona del medio): Whisper a veces oye la
    # primera toma en un tramo y la segunda en otro ("¿Cómo podés...?" en 0,0 y en 1,5). La misma palabra oída por dos
    # tramos a menos de 0,45 s es una sola.
    ws = []
    for c, (t, d) in enumerate(zip(inis, res)):
        for w in d["words"]:
            n = norm(w["word"])
            if n:
                ws.append((w["start"], n, w["word"].strip(), c))
    ws.sort()
    out = []
    for w in ws:
        if any(o[1] == w[1] and o[3] != w[3] and abs(w[0] - o[0]) < 0.45 for o in out[-8:]):
            continue
        out.append(w)
    return [w[:3] for w in out]


def buscar(ws):
    hall = []
    for i in range(len(ws) - 1):
        s, n, _ = ws[i]
        pegada = ws[i + 1][0] - s < 0.7                  # "un un", "de de": tartamudeo aunque sea palabra chica
        if n == ws[i + 1][1] and (pegada or (n not in CHICAS and len(n) > 2)):
            ctx = " ".join(x[2] for x in ws if s - 1.5 <= x[0] <= s + 2.5)
            hall.append((s, f"«{ws[i][2]} {ws[i + 1][2]}»: {ctx}"))
    for k in (4, 3, 2):
        for i in range(len(ws) - k):
            g = [x[1] for x in ws[i:i + k]]
            if all(x in CHICAS for x in g):
                continue
            for j in range(i + k, len(ws) - k + 1):
                if ws[j][0] - ws[i + k - 1][0] > LEJOS:
                    break
                if [x[1] for x in ws[j:j + k]] == g:
                    ctx = " ".join(x[2] for x in ws if ws[i][0] - 1.5 <= x[0] <= ws[j][0] + 2.5)
                    hall.append((ws[i][0], f"«{' '.join(x[2] for x in ws[i:i + k])}» en {ws[i][0]:.1f} y {ws[j][0]:.1f}: {ctx}"))
                    break
    vistos, out = [], []
    for s, txt in sorted(hall):
        if any(abs(s - v) < 1.5 for v in vistos):
            continue
        vistos.append(s); out.append((s, txt))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    T = Path(a[0])
    wav = Path(a[a.index("--wav") + 1]) if "--wav" in a else T / "tmp/voz.wav"
    ws = palabras(wav)
    hall = buscar(ws)
    rep = T / "control/repeticiones.txt"
    rep.parent.mkdir(exist_ok=True)
    lineas = [f"{s:7.1f} s  {t}" for s, t in hall]
    rep.write_text("\n".join(lineas) + "\n" if lineas else "sin repeticiones\n")
    if not hall:
        print("repeticiones: ninguna ✅")
        sys.exit(0)
    print(f"repeticiones: {len(hall)} para revisar. Leer cada una: si la primera toma quedó trunca o se dice igual de nuevo"
          " (se corrigió), sacar la PRIMERA; si es a propósito (enumeración, anáfora: 'le pasa a... también le pasa a'), dejarla"
          " y anotarla en CONTROL.md")
    print("\n".join(lineas))
    sys.exit(1)
