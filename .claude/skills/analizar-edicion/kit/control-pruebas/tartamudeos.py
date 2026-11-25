#!/usr/bin/env python3
"""Busca tropiezos que quedaron adentro del corte: palabras que el hablante dice mal y repite ("configura...
configuramos", "es- escribe"), arranques cortados y palabras dobladas (pedido del 29/09/26: "estás poniendo el error").

Por que pasan: Whisper (Groq) limpia las repeticiones al transcribir el crudo, el texto de cada BLOQUE se escribe
"corregido" y el motor se queda con todo lo que hay entre ini y fin salvo los silencios. El tropiezo queda en el audio
aunque el subtitulo diga la frase limpia.

Como lo busca: transcribe tmp/voz.wav (la voz ya cortada, misma linea de tiempo que el video y que Premiere) con un
prompt lleno de muletillas para que Whisper transcriba literal, y la compara palabra por palabra con los BLOQUES.
Toda palabra que se oye y no esta en el texto es sospechosa; si repite o empieza igual que la palabra de al lado es
un tropiezo seguro. Cada TROPIEZO se confirma transcribiendo SIN prompt solo ese tramo del crudo (el prompt puede hacer
que Whisper invente una muletilla del ejemplo donde el audio no se entiende: "Mmm, de nuevo" en un tramo limpio).

uso: ~/.local/share/demucs-venv/bin/python tartamudeos.py <carpeta_trabajo> [...]
     (antes: MUSICA=A python heras.py --solo-audio, para que tmp/voz.wav sea la del spec actual)
Deja salida/voz_literal_v3.json, voz_literal_turbo.json y salida/tartamudeos.txt: segundo del video, segundo del crudo, bloque, lo que se oye.
"""
from __future__ import annotations

import difflib, importlib.util, io, json, os, re, ssl, subprocess, sys, tempfile, unicodedata, urllib.error, uuid
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path.home() / ".claude/skills/edicion-clientea/scripts"))
from palabras import key_groq  # noqa: E402
sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
import transcripcion_comun as TC  # noqa: E402  (10/10/26: Groq con reintento, caché por huella, respaldo con candado)

# Whisper copia el estilo del prompt: con muletillas y repeticiones escritas, las deja en la transcripcion
PROMPT = ("Eh, mi equipo es... escribe, escribe tus guiones. Configura- configuramos tus campañas, eh, y y lanzamos. "
          "Este, o sea, trabajamos uno a... uno a uno contigo. Mmm, de nuevo.")


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


MODELOS = ("whisper-large-v3", "whisper-large-v3-turbo")   # ninguno agarra todo: se juntan los dos (29/09/26)


def groq_literal(wav: Path, key: str | None = None, modelo: str = "whisper-large-v3") -> dict:
    """Por el módulo común (key queda por compatibilidad: el módulo la busca). El mismo audio sale de la caché."""
    return TC.transcribir(Path(wav), modelo=modelo, idioma="es", prompt=PROMPT)


def cortes(T: Path):
    """[(salida, crudo_ini, crudo_fin)] de salida/cortes.txt."""
    out = []
    for l in (T / "salida" / "cortes.txt").read_text().splitlines():
        m = re.match(r"\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)", l)
        if m: out.append(tuple(map(float, m.groups())))
    return out


def a_crudo(t, cs):
    for o, a, b in reversed(cs):
        if t >= o: return a + (t - o)
    return t


def bloques(T: Path):
    cwd = os.getcwd(); os.chdir(T)
    try:
        spec = importlib.util.spec_from_file_location("spec_tt", T / "spec.py")
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    finally:
        os.chdir(cwd)
    return m.BLOQUES


def junto(ws):
    """Palabras pegadas y con los numeros en digitos: "5 mil, 10 mil" -> "500010000", "Ben Corde" -> "bencorde"."""
    t = " ".join(ws).lower().replace(".", "").replace(",", " ")
    t = re.sub(r"(\d+)\s*mil\b", lambda m: m.group(1) + "000", t)
    return norm(t.replace(" ", ""))


def es_tropiezo(oido, antes, despues):
    """La palabra de mas repite o empieza como la de al lado (configura/configuramos, es/escribe, y/y)."""
    for vec in (antes, despues):
        if not vec: continue
        if oido == vec or (len(oido) >= 2 and (vec.startswith(oido) or oido.startswith(vec[:max(2, len(vec) - 2)]))):
            return True
    return False


def revisar_modelo(T: Path, key: str, modelo: str):
    wav = T / "tmp" / "voz.wav"
    lit = T / "salida" / f"voz_literal_{modelo.split('-')[-1]}.json"
    if not lit.exists() or lit.stat().st_mtime < wav.stat().st_mtime:
        lit.write_text(json.dumps(groq_literal(wav, key, modelo), ensure_ascii=False, indent=1))
    d = json.loads(lit.read_text())
    oidas = [(w["word"].strip(), float(w["start"])) for w in d.get("words", []) if norm(w["word"])]
    esperadas = []   # (palabra, bloque)
    for b in bloques(T):
        esperadas += [(w, b["id"]) for w in b["texto"].replace("/", " ").split() if norm(w)]
    a = [norm(w) for w, _ in esperadas]; o = [norm(w) for w, _ in oidas]
    cs = cortes(T)
    prompt = {norm(w) for w in PROMPT.split()}
    hallazgos = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, o, autojunk=False).get_opcodes():
        if op == "equal" or j2 - j1 <= i2 - i1:
            continue          # solo lo que se oye DE MAS (insertado, o reemplazo con mas palabras)
        extra = oidas[j1:j2]
        # mismo contenido escrito distinto (nombres partidos, "4 mil" / "4.000", "la TAM" / "Latam"): no es tropiezo
        if op == "replace" and difflib.SequenceMatcher(None, junto([w for w, _ in extra]),
                                                       junto([w for w, _ in esperadas[i1:i2]])).ratio() >= 0.7:
            continue
        antes = a[i1 - 1] if i1 > 0 else None
        despues = a[i2] if i2 < len(a) else None
        seguro = any(es_tropiezo(norm(w), antes, despues) for w, _ in extra) or (op == "replace" and any(
            es_tropiezo(norm(w), x, None) for w, _ in extra for x in a[i1:i2]))
        # palabras que estan en el ejemplo del prompt ("o sea", "de nuevo", "eh"): Whisper puede inventarlas
        invento = all(norm(w) in prompt for w, _ in extra) and not seguro
        bid = esperadas[min(i1, len(esperadas) - 1)][1]
        t = extra[0][1]
        hallazgos.append(dict(t=round(t, 2), crudo=round(a_crudo(t, cs), 2), bloque=bid, seguro=seguro, invento=invento,
                              modelo=modelo.split("-")[-1], de_mas=" ".join(w for w, _ in extra),
                              se_oye=" ".join(w for w, _ in oidas[max(0, j1 - 3):j2 + 3]),
                              texto=" ".join(w for w, _ in esperadas[max(0, i1 - 3):i2 + 3])))
    return hallazgos


def revisar(T: Path, key: str):
    todos = []
    for m in MODELOS:
        for h in revisar_modelo(T, key, m):
            igual = next((x for x in todos if abs(x["t"] - h["t"]) < 0.6), None)
            if igual:
                igual["seguro"] |= h["seguro"]; igual["modelo"] += "+" + h["modelo"]
            else:
                todos.append(h)
    todos.sort(key=lambda h: h["t"])
    with open(T / "salida" / "tartamudeos.txt", "w") as f:
        for h in todos:
            f.write(f"{etiqueta(h)} {h['t']:6.2f}s (crudo {h['crudo']:6.2f}) {h['bloque']} [{h['modelo']}]"
                    f"  de mas: \"{h['de_mas']}\"  | se oye: {h['se_oye']}  | texto: {h['texto']}\n")
    return todos


def etiqueta(h):
    return "TROPIEZO" if h["seguro"] else ("invento? " if h["invento"] else "revisar ")


def main():
    key = key_groq()
    if not key: raise SystemExit("falta GROQ_API_KEY")
    for c in sys.argv[1:]:
        T = Path(c).expanduser()
        h = revisar(T, key)
        seguros = [x for x in h if x["seguro"]]
        print(f"== {T.name}: {len(seguros)} tropiezos, {len(h) - len(seguros)} a revisar")
        for x in h:
            print(f"   {etiqueta(x)} {x['t']:6.2f}s  {x['bloque']} [{x['modelo']}]  de mas: \"{x['de_mas']}\"  | se oye: {x['se_oye']}")


if __name__ == "__main__":
    main()
