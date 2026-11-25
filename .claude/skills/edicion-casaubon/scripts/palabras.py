#!/usr/bin/env python3
"""Transcripcion con tiempos por palabra de uno o varios videos.

Uso:
    python3 palabras.py <out_dir> <video> [<video> ...]           # Groq si hay key, si no whisper local
    python3 palabras.py --local <out_dir> <video> [<video> ...]   # whisper local (tiempos mas finos)
    python3 palabras.py --groq  <out_dir> <video> [<video> ...]   # forzar Groq (whisper-large-v3)
    opcionales: --idioma es (o env IDIOMA; IDIOMA_LOCAL para el local)  --modelo turbo

Por cada video deja en <out_dir>:
    <nombre>.json  {"text", "segments": [{start,end,text}], "words": [{word,start,end}], "motor"}
    <nombre>.txt   una palabra por linea con su inicio y fin
Si el .json ya existe, lo saltea.

Groq: la key se busca en GROQ_API_KEY, ~/.config/edicion-clientea/.env, ~/.config/watch/.env o el llavero
(una linea GROQ_API_KEY=...). Es gratis en https://console.groq.com/keys.
Whisper local: el del instalador (~/.local/share/edicion-clientea/venv/bin/whisper) o el del PATH.

Desde 10/10/26 Groq va por ~/Claude-bases/kit-cortes/transcripcion_comun.py: reintenta el 429, parte audios largos,
guarda en la caché compartida (el mismo audio no se paga dos veces) y solo cae a Whisper local (mlx large-v3, con
candado) si rechazan la clave o se llegó al tope de gasto. --local sigue siendo whisper small (tiempos finos),
adentro del candado de la Mac (2 Whisper locales a la vez como mucho) y con caché.
"""
from __future__ import annotations

import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

VENV = Path(os.environ.get("EDICION_KRUCEROS_VENV", Path.home() / ".local/share/edicion-clientea/venv"))
sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
import transcripcion_comun as TC  # noqa: E402  (Groq con reintento y tramos, caché por huella, candado de Whisper)


def key_groq() -> str | None:
    """La importan verificar.py, tartamudeos.py y otros: queda como función."""
    return TC.key_groq()


def whisper_exe() -> str | None:
    for c in (VENV / "bin/whisper", shutil.which("whisper"), Path.home() / "Library/Python/3.9/bin/whisper"):
        if c and Path(c).exists():
            return str(c)
    return None


def groq(video: Path, idioma: str = "es", key: str | None = None, modelo: str = "whisper-large-v3") -> dict:
    """Groq por el módulo común (key: se ignora, el módulo la busca; queda por compatibilidad)."""
    d = TC.transcribir(Path(video), modelo=modelo, idioma=idioma)
    words = [{"word": w["word"], "start": w["start"], "end": w["end"]} for w in d["words"]]
    segs = [{"start": s["start"], "end": s["end"], "text": s["text"]} for s in d["segments"]]
    if not words:
        raise SystemExit("Groq no devolvio palabras: correr con --local")
    return {"text": d["text"], "segments": segs, "words": words, "motor": d["motor"]}


def local(video: Path, idioma: str) -> dict:
    """whisper (openai) small: tiempos finos. Con candado de la Mac y caché por huella del audio."""
    exe = whisper_exe()
    if not exe:
        raise SystemExit("No hay whisper local: correr el instalador (instalar.sh) o usar una key de Groq.")
    pcm = TC.pcm_de(Path(video))
    k = TC.clave(TC.huella(pcm), "small", idioma, None, True, True, "openai-whisper-local")
    d = TC.cache_leer(k)
    if d is None:
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "a.wav"
            TC.wav_de(pcm, wav)      # el mismo PCM mono 16 kHz que whisper sacaría del video
            with TC.lugar_whisper():
                subprocess.run([exe, str(wav), "--model", "small", "--language", idioma, "--output_format", "json",
                                "--output_dir", td, "--verbose", "False", "--temperature", "0",
                                "--word_timestamps", "True"],
                               check=True, env=dict(os.environ, OMP_NUM_THREADS="6"),
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            j = Path(td) / "a.json"
            if not j.exists():
                raise SystemExit(f"whisper local no produjo nada para {video.name}")
            d = json.load(open(j))
        TC.cache_guardar(k, d)
    words = [{"word": w["word"].strip(), "start": float(w["start"]), "end": float(w["end"])}
             for s in d["segments"] for w in s.get("words", [])]
    segs = [{"start": s["start"], "end": s["end"], "text": s["text"].strip()} for s in d["segments"]]
    return {"text": d.get("text", "").strip(), "segments": segs, "words": words, "motor": "local-small"}


def main():
    args = sys.argv[1:]
    forzar_local, forzar_groq = "--local" in args, "--groq" in args
    args = [a for a in args if a not in ("--local", "--groq")]
    idioma, modelo = os.environ.get("IDIOMA", "es"), "whisper-large-v3"
    if "--idioma" in args:
        i = args.index("--idioma"); idioma = args[i + 1]; del args[i:i + 2]
    if "--modelo" in args:
        i = args.index("--modelo"); modelo = args[i + 1]; del args[i:i + 2]
    idioma_local = os.environ.get("IDIOMA_LOCAL") or ("Spanish" if idioma == "es" else idioma)
    if len(args) < 2:
        raise SystemExit(__doc__)
    key = key_groq()
    if forzar_groq and not key:
        raise SystemExit("No hay GROQ_API_KEY (ver el LEEME).")
    # Leandro (02/10/26) había puesto "todo local". 10/10/26: la Mac se reinició 4 veces por Whisper locales en
    # paralelo; vuelve a Groq por defecto (con caché y candado). Local solo con --local o sin key.
    usar_local = forzar_local or not key
    out = Path(args[0]); out.mkdir(parents=True, exist_ok=True)
    for v in map(Path, args[1:]):
        if not v.exists():
            raise SystemExit(f"No existe {v}")
        dest = out / f"{v.stem}.json"
        if dest.exists():
            print(f"YA   {v.stem}"); continue
        d = local(v, idioma_local) if usar_local else groq(v, idioma, key, modelo)
        dest.write_text(json.dumps(d, ensure_ascii=False, indent=1))
        with open(out / f"{v.stem}.txt", "w") as f:
            for w in d["words"]:
                f.write(f"{w['start']:7.2f} {w['end']:7.2f}  {w['word']}\n")
        print(f"OK   {v.stem}  {len(d['words'])} palabras  ({d['motor']})")


if __name__ == "__main__":
    main()
