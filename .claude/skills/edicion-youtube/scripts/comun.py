"""Funciones compartidas de edicion-youtube (palabras de la transcripcion, normalizar texto, tema)."""
import json, re, unicodedata
from pathlib import Path

PY = str(Path.home() / ".local/share/demucs-venv/bin/python")          # numpy, cv2, PIL, soundfile
PY_MLX = str(Path.home() / ".venvs/mlx-whisper/bin/python")           # mlx-whisper (transcripcion local)


def norm(s):
    """minusculas, sin tildes ni signos: para comparar palabras"""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ%]+", "", s)


def palabras(T, plan=None):
    """lista de palabras {word, start, end} de la transcripcion (plan["palabras"] o palabras/crudo.json)"""
    T = Path(T)
    ruta = T / (plan or {}).get("palabras", "palabras/crudo.json")
    return json.load(open(ruta))["words"]


def palabra(ws, texto, t, campo="start"):
    """la palabra 'texto' mas cercana al segundo t (del crudo); devuelve su start (o end)"""
    n = norm(texto)
    cand = [w for w in ws if norm(w["word"]) == n] or [w for w in ws if n and n in norm(w["word"])]
    if not cand:
        raise SystemExit(f"ERROR: no encuentro la palabra '{texto}' en la transcripcion (cerca de {t})")
    w = min(cand, key=lambda w: abs(w["start"] - t))
    if abs(w["start"] - t) > 3:
        print(f"AVISO: '{texto}~{t}': la mas cercana esta en {w['start']:.2f}")
    return w[campo]


def tiempo(ws, v, campo="start"):
    """numero (segundo del crudo) o "palabra~segundo" -> segundo del crudo"""
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"^(.+?)~\s*([\d.]+)$", str(v).strip())
    if not m:
        raise SystemExit(f"ERROR: tiempo invalido '{v}' (usar segundos o 'palabra~segundos')")
    return palabra(ws, m.group(1), float(m.group(2)), campo)


def alinear(ws, frase, t):
    """'= intereses sobre los intereses' + t -> [[palabra, segundo], ...] con los tiempos de la transcripcion.
    La primera palabra se busca cerca de t; las demas, en orden despues. Los simbolos ('=', '+', '→') toman el
    tiempo de la palabra siguiente - 0,25 s. Si una palabra no aparece, queda 0,3 s despues de la anterior (AVISO)."""
    toks = frase.split()
    out, pos, prev = [], None, None
    for i, tok in enumerate(toks):
        n = norm(tok)
        if not n:                                   # simbolo: se resuelve abajo
            out.append([tok, None]); continue
        ini = 0 if pos is None else pos + 1
        cand = [k for k in range(ini, len(ws)) if norm(ws[k]["word"]) == n]
        if pos is None:
            cand = sorted(cand, key=lambda k: abs(ws[k]["start"] - t))
            cand = [k for k in cand if abs(ws[k]["start"] - t) < 4]
        else:
            cand = [k for k in cand if ws[k]["start"] - ws[pos]["start"] < 6]
        if cand:
            pos = cand[0]; out.append([tok, ws[pos]["start"]])
        else:
            print(f"AVISO: '{tok}' de '{frase}' no esta en la transcripcion cerca de {t}: queda 0,3 s despues de la anterior")
            out.append([tok, "sigue"])
    # simbolos: palabra siguiente - 0,25; faltantes: anterior + 0,3
    for i in range(len(out)):
        if out[i][1] is None:
            sig = next((o[1] for o in out[i + 1:] if isinstance(o[1], float)), None)
            out[i][1] = (sig - 0.25) if sig is not None else (t if i == 0 else None)
    for i in range(len(out)):
        if out[i][1] in (None, "sigue"):
            out[i][1] = (out[i - 1][1] + 0.3) if i else t
    return out
