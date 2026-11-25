#!/usr/bin/env python3
"""Transcripción común de las skills (10/10/26): Groq primero, caché compartida, Whisper local solo de respaldo.

Por qué existe: el pedido a Groq estaba escrito 7 veces (palabras.py x5, verificar, tartamudeos, youtube, watch), sin
reintentar el 429, sin partir audios largos, cayendo a Whisper local ante cualquier error y sin candado: el 10/10/26
la Mac se reinició 4 veces por ~15 Whisper locales abiertos a la vez. Y el mismo audio se pagaba varias veces.

Qué da:
- `lugar_whisper()`: candado de toda la Mac (WHISPER_A_LA_VEZ = 2, sumando todos los chats). Usa los mismos
  ~/.local/share/whisper-venv/.lugar-N.lock que verificar.py de clipear-podcast. Todo Whisper o modelo pesado local va
  adentro de un `with lugar_whisper():`.
- `transcribir(audio, ...)` y `transcribir_lote([...], ...)`: Groq con reintento ante 429/5xx/red (lee "try again in
  1h2m3s" y el retry-after). Cae a Whisper local (mlx, el MISMO modelo) SOLO si no hay clave, Groq rechaza la clave
  (401/403), se llegó al tope de gasto o a la cuota diaria. El respaldo local carga el modelo una vez por lote, con
  candado.
- Audio: PCM mono 16 kHz de 16 bits mandado como FLAC (sin pérdida). Si pasa de ~690 s se parte en tramos con 3 s de
  solape y se une por palabra sin duplicar (de cada tramo queda lo que empieza en su parte).
- Caché: ~/Claude-bases/.cache-transcripciones/<ab>/<clave>.json, clave = sha256 del PCM + modelo + prompt + idioma +
  granularidades + motor. El mismo audio no se paga dos veces en ningún chat ni skill.

Formato que devuelve (como verbose_json de Groq, con los tiempos ya en la línea de tiempo de la fuente):
  {"text", "segments": [{start, end, text, ...}], "words": [{word, start, end}], "motor", "modelo"}

Audio de entrada (cada elemento del lote): ruta (archivo entero), (ruta, ini, dur) (un rango; los tiempos salen en
segundos de la fuente), np.ndarray float32 mono 16 kHz, o bytes PCM s16le mono 16 kHz.

CLI (pruebas):  python3 transcripcion_comun.py <audio> [--modelo turbo] [--idioma es] [--prompt "..."] [--ini S --dur S]
                [--local] [--resumen]
                python3 transcripcion_comun.py --con-candado <comando> [args...]   (Whisper local por CLI, con candado)
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import re
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import uuid
from pathlib import Path
from urllib.request import Request, urlopen

SR = 16000
VERSION = 1                                   # entra en la clave de la caché
CACHE = Path(os.environ.get("TRANSCRIPCION_CACHE", Path.home() / "Claude-bases/.cache-transcripciones"))
TRAMO = 690.0                                 # 690 s de PCM s16 16 kHz = 22 MB: el FLAC nunca pasa los 25 MB de Groq
SOLAPE = 3.0
WPY = Path.home() / ".local/share/whisper-venv/bin/python"     # venv con mlx_whisper
LUGARES = Path.home() / ".local/share/whisper-venv"            # los .lugar-N.lock (los mismos que usaba verificar.py)
WHISPER_A_LA_VEZ = 2
URL = "https://api.groq.com/openai/v1/audio/transcriptions"
MODELOS = {"v3": "whisper-large-v3", "large-v3": "whisper-large-v3", "whisper-large-v3": "whisper-large-v3",
           "turbo": "whisper-large-v3-turbo", "large-v3-turbo": "whisper-large-v3-turbo",
           "whisper-large-v3-turbo": "whisper-large-v3-turbo"}
MLX = {"whisper-large-v3": "mlx-community/whisper-large-v3-mlx",
       "whisper-large-v3-turbo": "mlx-community/whisper-large-v3-turbo"}
PARALELO = int(os.environ.get("GROQ_PARALELO", "8"))
INTENTOS = 12

_lock = threading.Lock()
_BLOQUEO: str | None = None                   # motivo si en este proceso Groq ya quedó bloqueado (gasto, clave, cuota)
ESTAD = {"groq": 0, "groq_seg": 0.0, "cache": 0, "local": 0, "local_seg": 0.0, "esperas_429": 0}


class GroqBloqueado(Exception):
    """Groq no va a responder en un rato: clave rechazada, tope de gasto o cuota diaria."""


def log(msg: str):
    print(f"[transcripcion] {msg}", file=sys.stderr, flush=True)


def modelo_groq(m: str) -> str:
    return MODELOS.get(m, m)


# ------------------------------------------------------------------ clave
def key_groq() -> str | None:
    """GROQ_API_KEY del entorno, de ~/.config/edicion-clientea/.env, ~/.config/watch/.env o del llavero."""
    if os.environ.get("GROQ_API_KEY"):
        return os.environ["GROQ_API_KEY"].strip()
    for p in (Path.home() / ".config/edicion-clientea/.env", Path.home() / ".config/watch/.env"):
        if p.exists():
            for linea in p.read_text().splitlines():
                k, _, v = linea.strip().partition("=")
                if k.strip() == "GROQ_API_KEY" and v.strip():
                    return v.strip().strip("'\"")
    try:
        r = subprocess.run(["security", "find-generic-password", "-s", "GROQ_API_KEY", "-w"],
                           capture_output=True, text=True)
        return r.stdout.strip() or None
    except OSError:
        return None


# ------------------------------------------------------------------ candado
@contextlib.contextmanager
def lugar_whisper():
    """Espera un lugar libre (candado de archivo compartido entre procesos) antes de abrir un Whisper local.
    Tope para toda la Mac (10/10/26): cada Whisper local ocupa 3-5 GB; con ~15 abiertos la Mac se reinició 4 veces."""
    import fcntl
    LUGARES.mkdir(parents=True, exist_ok=True)
    avisado = False
    while True:
        for i in range(WHISPER_A_LA_VEZ):
            f = open(LUGARES / f".lugar-{i}.lock", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                f.close(); continue
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN); f.close()
            return
        if not avisado:
            log(f"esperando lugar para Whisper local (ya hay {WHISPER_A_LA_VEZ} abiertos en la Mac)"); avisado = True
        time.sleep(1)


# ------------------------------------------------------------------ audio
def pcm_de(audio, ini: float | None = None, dur: float | None = None) -> bytes:
    """PCM s16le mono 16 kHz de una ruta (entera o un rango), de un np.ndarray float32 a 16 kHz o de bytes PCM."""
    if isinstance(audio, (bytes, bytearray)):
        return bytes(audio)
    if not isinstance(audio, (str, Path)):        # np.ndarray float
        import numpy as np
        x = np.asarray(audio, dtype=np.float64)
        return (np.clip(x, -1.0, 1.0) * 32767.0).round().astype("<i2").tobytes()
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if ini is not None:
        cmd += ["-ss", f"{max(0.0, float(ini)):.3f}"]
    cmd += ["-i", str(audio)]
    if dur is not None:
        cmd += ["-t", f"{float(dur):.3f}"]
    cmd += ["-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-acodec", "pcm_s16le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg no pudo leer el audio de {audio}: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout


def flac_de(pcm: bytes) -> bytes:
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "a.flac"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "flac", "-sample_fmt", "s16", str(f)], input=pcm, check=True)
        return f.read_bytes()


def wav_de(pcm: bytes, dest: Path):
    import wave
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)


# ------------------------------------------------------------------ caché
def huella(pcm: bytes) -> str:
    return hashlib.sha256(pcm).hexdigest()


def clave(h: str, modelo: str, idioma: str | None, prompt: str | None, palabras: bool, segmentos: bool,
          motor: str, extra: dict | None = None) -> str:
    d = {"v": VERSION, "audio": h, "modelo": modelo, "idioma": idioma or "", "prompt": prompt or "",
         "gran": [g for g, ok in (("word", palabras), ("segment", segmentos)) if ok], "motor": motor,
         "extra": extra or {}}
    return hashlib.sha256(json.dumps(d, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def cache_ruta(k: str) -> Path:
    return CACHE / k[:2] / f"{k}.json"


def cache_leer(k: str) -> dict | None:
    p = cache_ruta(k)
    if p.exists():
        try:
            return json.loads(p.read_text())
        except (OSError, json.JSONDecodeError):
            return None
    return None


def cache_guardar(k: str, d: dict):
    p = cache_ruta(k)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False))
    os.replace(tmp, p)


# ------------------------------------------------------------------ Groq
def espera_429(msg: str, headers=None) -> float | None:
    """Segundos a esperar según el mensaje ("try again in 1h2m3.5s", "2h3m", "350ms") o el retry-after."""
    t = 0.0
    m = re.search(r"try again in\s+((?:[\d.]+(?:h|ms|m|s))+)", msg)
    if m:
        for v, u in re.findall(r"([\d.]+)(h|ms|m|s)", m.group(1)):
            t += float(v) * {"h": 3600, "m": 60, "s": 1, "ms": 0.001}[u]
    ra = None
    try:
        ra = float(headers.get("retry-after")) if headers is not None and headers.get("retry-after") else None
    except (TypeError, ValueError):
        ra = None
    t = max(t, ra or 0.0)
    return t or None


def es_bloqueo(code: int, msg: str) -> str | None:
    """Motivo si Groq no va a andar en un rato (ir a lo local); None si es pasajero o es otro error."""
    if code in (401, 403):
        return f"Groq rechazó la clave ({code})"
    if re.search(r"spend[_ ]?limit|spending|billing", msg, re.I) or code == 402:
        return "Groq llegó al tope de gasto"
    if code == 429 and re.search(r"per day|\((?:ASD|RPD|TPD)\)|daily", msg, re.I):
        return "Groq llegó a la cuota diaria"
    return None


def _multipart(campos: list[tuple[str, str]], datos: bytes) -> tuple[bytes, str]:
    b = f"----Transcripcion{uuid.uuid4().hex}"
    buf = io.BytesIO()
    for k, v in campos:
        buf.write(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    buf.write(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.flac"\r\n'
              f"Content-Type: audio/flac\r\n\r\n".encode())
    buf.write(datos); buf.write(f"\r\n--{b}--\r\n".encode())
    return buf.getvalue(), b


def pedir_groq(flac: bytes, modelo: str, idioma: str | None, prompt: str | None, palabras: bool, segmentos: bool,
               key: str) -> dict:
    """Un pedido a Groq con reintentos. GroqBloqueado si la clave, el gasto o la cuota diaria lo cortan."""
    campos = [("model", modelo), ("response_format", "verbose_json"), ("temperature", "0")]
    if idioma:
        campos.append(("language", idioma))
    if prompt:
        campos.append(("prompt", prompt))
    if palabras:
        campos.append(("timestamp_granularities[]", "word"))
    if segmentos:
        campos.append(("timestamp_granularities[]", "segment"))
    body, b = _multipart(campos, flac)
    red = 0
    for intento in range(INTENTOS):
        if os.environ.get("TRANSCRIPCION_SIMULAR_429") and intento == 0:     # prueba del reintento (sin pedir)
            log("429 simulado: Groq pide esperar 1.5s (prueba)"); ESTAD["esperas_429"] += 1
            time.sleep(espera_429("Please try again in 1.5s") + 0.5); continue
        req = Request(URL, data=body, method="POST",
                      headers={"Authorization": f"Bearer {key}", "Content-Type": f"multipart/form-data; boundary={b}",
                               "User-Agent": "skills-transcripcion/1.0 (+claude-code; python-urllib)"})
        try:
            with urlopen(req, timeout=600, context=ssl.create_default_context()) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")
            motivo = es_bloqueo(e.code, msg)
            if motivo:
                raise GroqBloqueado(f"{motivo}: {msg[:200]}")
            if e.code == 429:
                espera = espera_429(msg, e.headers) or 10 * (intento + 1)
                with _lock:
                    ESTAD["esperas_429"] += 1
                log(f"Groq pide esperar {espera:.0f} s (límite por hora)")
                time.sleep(espera + 1)
                continue
            if e.code >= 500:
                red += 1
                time.sleep(min(60, 5 * red))
                continue
            raise RuntimeError(f"Groq respondió {e.code}: {msg[:300]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            red += 1
            log(f"red: {type(e).__name__} {e}; reintento")
            time.sleep(min(60, 5 * red))
    raise RuntimeError(f"Groq no respondió después de {INTENTOS} intentos")


def normalizar(d: dict) -> dict:
    words = [{"word": str(w.get("word", "")).strip(), "start": float(w["start"]), "end": float(w["end"])}
             for w in d.get("words") or []]
    for w, o in zip(words, d.get("words") or []):
        if "probability" in o:
            w["probability"] = float(o["probability"])
    segs = []
    for s in d.get("segments") or []:
        x = {"start": float(s["start"]), "end": float(s["end"]), "text": str(s.get("text", "")).strip()}
        for k in ("avg_logprob", "no_speech_prob", "compression_ratio"):
            if k in s:
                x[k] = s[k]
        segs.append(x)
    return {"text": str(d.get("text", "")).strip(), "segments": segs, "words": words}


# ------------------------------------------------------------------ Whisper local (respaldo, un proceso por lote)
COD_LOCAL = r"""
import json, sys
import mlx_whisper as m
trabajos = json.load(open(sys.argv[1]))
for t in trabajos:   # vienen ordenados por modelo: cada modelo se carga una vez
    kw = dict(path_or_hf_repo=t["repo"], word_timestamps=t["palabras"], condition_on_previous_text=False)
    if t.get("idioma"): kw["language"] = t["idioma"]
    if t.get("prompt"): kw["initial_prompt"] = t["prompt"]
    if t.get("temperatura") is not None: kw["temperature"] = t["temperatura"]
    r = m.transcribe(t["wav"], **kw)
    segs, words = [], []
    for s in r["segments"]:
        segs.append({"start": s["start"], "end": s["end"], "text": s["text"].strip(), "avg_logprob": s.get("avg_logprob"),
                     "no_speech_prob": s.get("no_speech_prob"), "compression_ratio": s.get("compression_ratio")})
        for w in s.get("words", []):
            words.append({"word": w["word"].strip(), "start": w["start"], "end": w["end"],
                          "probability": w.get("probability", 0.0)})
    json.dump({"text": r["text"].strip(), "segments": segs, "words": words}, open(t["out"], "w"), ensure_ascii=False)
    print("ok", flush=True)
"""


def whisper_local_lote(trabajos: list[dict]) -> list[dict]:
    """trabajos: [{pcm, modelo, idioma, prompt, palabras, temperatura}] -> [verbose_json normalizado]. Un solo proceso
    para toda la lista (el modelo se carga una vez por modelo), adentro del candado de la Mac."""
    if not trabajos:
        return []
    if not WPY.exists():
        raise RuntimeError(f"No hay Whisper local ({WPY}) y Groq no está disponible")
    with tempfile.TemporaryDirectory() as td:
        lista = []
        for i, t in enumerate(trabajos):
            wav = Path(td) / f"{i:05d}.wav"
            wav_de(t["pcm"], wav)
            lista.append({"i": i, "wav": str(wav), "out": str(Path(td) / f"{i:05d}.json"), "repo": MLX[t["modelo"]],
                          "idioma": t.get("idioma"), "prompt": t.get("prompt"), "palabras": bool(t.get("palabras", True)),
                          "temperatura": t.get("temperatura", 0.0)})
        lista.sort(key=lambda x: (x["repo"], x["i"]))
        (Path(td) / "lista.json").write_text(json.dumps(lista))
        seg = sum(len(t["pcm"]) / 2 / SR for t in trabajos)
        log(f"Whisper local (mlx): {len(trabajos)} audio(s), {seg:.0f} s, modelo(s) "
            f"{', '.join(sorted({t['modelo'] for t in trabajos}))}")
        with lugar_whisper():
            subprocess.run([str(WPY), "-c", COD_LOCAL, str(Path(td) / "lista.json")], check=True,
                           stdout=subprocess.DEVNULL, env={**os.environ, "HF_HUB_OFFLINE": "1"})
        with _lock:
            ESTAD["local"] += len(trabajos); ESTAD["local_seg"] += seg
        return [normalizar(json.loads(Path(x["out"]).read_text())) for x in sorted(lista, key=lambda x: x["i"])]


# ------------------------------------------------------------------ lote
def _tramos(n_muestras: int) -> list[tuple[int, int, int, int]]:
    """[(a, b, keep_a, keep_b)] en muestras: el tramo que se manda y la parte de la que se quedan las palabras."""
    T, S = int(TRAMO * SR), int(SOLAPE * SR)
    if n_muestras <= T:
        return [(0, n_muestras, 0, n_muestras)]
    out, k = [], 0
    while k * T < n_muestras:
        ka, kb = k * T, min((k + 1) * T, n_muestras)
        out.append((max(0, ka - S), min(n_muestras, kb + S), ka, kb))
        k += 1
    return out


def transcribir_lote(audios: list, modelo: str = "whisper-large-v3", idioma: str | None = "es",
                     prompt: str | None = None, palabras: bool = True, segmentos: bool = True, motor: str = "auto",
                     temperatura_local: float | None = 0.0, paralelo: int | None = None) -> list[dict]:
    """Transcribe una lista de audios (ver el docstring del módulo). motor: "auto" (Groq; local solo si no hay clave,
    se rechaza la clave, tope de gasto o cuota diaria), "groq" (nunca local: error si Groq está bloqueado) o "local"
    (mlx, mismo modelo; caché aparte)."""
    global _BLOQUEO
    modelo = modelo_groq(modelo)
    ext = {} if motor != "local" or temperatura_local == 0.0 else {"temp": temperatura_local}
    familia = "local" if motor == "local" else "groq"
    items = []           # por audio: (offset, [(clave, pcm, a_seg, keep_a_seg, keep_b_seg)])
    for au in audios:
        ini = dur = None
        if isinstance(au, tuple):
            au, ini, dur = au
        pcm = pcm_de(au, ini, dur)
        off = float(ini or 0.0)
        partes = []
        for a, b, ka, kb in _tramos(len(pcm) // 2):
            p = pcm[2 * a:2 * b]
            partes.append((clave(huella(p), modelo, idioma, prompt, palabras, segmentos, familia, ext), p,
                           a / SR, ka / SR, kb / SR))
        items.append((off, partes))

    res: dict[str, dict] = {}
    faltan: dict[str, bytes] = {}
    for _, partes in items:
        for k, p, *_ in partes:
            if k in res or k in faltan:
                continue
            c = cache_leer(k)
            if c is not None:
                res[k] = c
                with _lock:
                    ESTAD["cache"] += 1
            elif len(p) < 2 * int(0.05 * SR):          # menos de 50 ms: nada que oír, no se pide
                res[k] = {"text": "", "segments": [], "words": [], "motor": "vacío", "modelo": modelo}
            else:
                faltan[k] = p

    local_ks: list[str] = []
    if faltan:
        key = key_groq() if motor != "local" else None
        if motor == "local":
            local_ks = list(faltan)
        elif not key or _BLOQUEO:
            if motor == "groq":
                raise GroqBloqueado(_BLOQUEO or "No hay GROQ_API_KEY")
            if not key:
                log("no hay GROQ_API_KEY: voy a Whisper local")
            local_ks = list(faltan)
        else:
            from concurrent.futures import ThreadPoolExecutor

            def uno(k):
                if _BLOQUEO:
                    return k, None
                p = faltan[k]
                try:
                    d = pedir_groq(flac_de(p), modelo, idioma, prompt, palabras, segmentos, key)
                except GroqBloqueado as e:
                    return k, e
                with _lock:
                    ESTAD["groq"] += 1; ESTAD["groq_seg"] += len(p) / 2 / SR
                out = normalizar(d)
                out.update(motor="groq", modelo=modelo)
                cache_guardar(k, out)
                return k, out

            n = max(1, min(paralelo or PARALELO, len(faltan)))
            with ThreadPoolExecutor(n) as ex:
                for k, out in ex.map(uno, list(faltan)):
                    if isinstance(out, GroqBloqueado):
                        if not _BLOQUEO:
                            _BLOQUEO = str(out)
                            log(f"{out}. Sigo con Whisper local (de a uno, con candado).")
                        local_ks.append(k)
                    elif out is None:
                        local_ks.append(k)
                    else:
                        res[k] = out
            if local_ks and motor == "groq":
                raise GroqBloqueado(_BLOQUEO or "Groq bloqueado")
        if local_ks:
            outs = whisper_local_lote([{"pcm": faltan[k], "modelo": modelo, "idioma": idioma, "prompt": prompt,
                                        "palabras": palabras, "temperatura": temperatura_local} for k in local_ks])
            for k, out in zip(local_ks, outs):
                out.update(motor="mlx" if motor == "local" else "mlx (respaldo de Groq)", modelo=modelo)
                cache_guardar(k, out)
                res[k] = out

    salida = []
    for off, partes in items:
        if len(partes) == 1:
            d = res[partes[0][0]]
            sh = lambda t: round(t + off, 3)
            words = [dict(w, start=sh(w["start"]), end=sh(w["end"])) for w in d["words"]]
            segs = [dict(s, start=sh(s["start"]), end=sh(s["end"])) for s in d["segments"]]
            salida.append({"text": d["text"], "segments": segs, "words": words, "motor": d.get("motor", "groq"),
                           "modelo": modelo})
            continue
        words, segs, motores = [], [], set()
        for k, _, a, ka, kb in partes:       # de cada tramo, lo que empieza en su parte (el solape solo da contexto)
            d = res[k]; motores.add(d.get("motor", "groq"))
            words += [dict(w, start=round(w["start"] + a + off, 3), end=round(w["end"] + a + off, 3))
                      for w in d["words"] if ka <= w["start"] + a < kb]
            segs += [dict(s, start=round(s["start"] + a + off, 3), end=round(s["end"] + a + off, 3))
                     for s in d["segments"] if ka <= s["start"] + a < kb]
        salida.append({"text": " ".join(s["text"] for s in segs).strip(), "segments": segs, "words": words,
                       "motor": "+".join(sorted(motores)), "modelo": modelo, "tramos": len(partes)})
    return salida


def transcribir(audio, ini: float | None = None, dur: float | None = None, **kw) -> dict:
    """Un solo audio: ruta (entera o con ini/dur), np.ndarray float32 16 kHz o bytes PCM. Ver transcribir_lote."""
    a = (audio, ini, dur) if (ini is not None or dur is not None) else audio
    return transcribir_lote([a], **kw)[0]


def resumen() -> str:
    e = ESTAD
    return (f"Groq: {e['groq']} pedido(s), {e['groq_seg']:.0f} s · caché: {e['cache']} · local: {e['local']} "
            f"({e['local_seg']:.0f} s) · esperas 429: {e['esperas_429']}")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--con-candado":
        # 10/10/26: para Whisper local por línea de comandos en los SKILL.md (p. ej. `whisper ... --model medium`):
        # python3 transcripcion_comun.py --con-candado <comando> [args...]  -> corre el comando dentro del candado.
        with lugar_whisper():
            sys.exit(subprocess.run(sys.argv[2:]).returncode)
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("audio")
    ap.add_argument("--modelo", default="whisper-large-v3")
    ap.add_argument("--idioma", default="es")
    ap.add_argument("--prompt", default=None)
    ap.add_argument("--ini", type=float, default=None)
    ap.add_argument("--dur", type=float, default=None)
    ap.add_argument("--local", action="store_true", help="Whisper local (mlx), con candado")
    ap.add_argument("--resumen", action="store_true", help="solo el texto y el resumen de pedidos")
    a = ap.parse_args()
    d = transcribir(a.audio, a.ini, a.dur, modelo=a.modelo, idioma=a.idioma, prompt=a.prompt,
                    motor="local" if a.local else "auto")
    if a.resumen:
        print(d["text"]); print(f"{len(d['words'])} palabras · motor {d['motor']}")
    else:
        print(json.dumps(d, ensure_ascii=False, indent=1))
    log(resumen())


if __name__ == "__main__":
    main()
