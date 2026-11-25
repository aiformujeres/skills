#!/usr/bin/env python3
"""Paso 2: palabras con tiempos del crudo -> <T>/palabras/crudo.json {text, segments, words[{word,start,end}], motor}.
Groq (whisper-large-v3) por ~/Claude-bases/kit-cortes/transcripcion_comun.py (10/10/26): reintenta el 429, parte los
audios largos en tramos (antes: "más de 24 MB -> local") y guarda en la caché compartida. Cae a Whisper local (mlx,
con el candado de la Mac) solo si no hay clave, la rechazan, o Groq llegó al tope de gasto o a la cuota diaria.
--local: mlx-whisper large-v3-turbo, con candado (2 Whisper locales a la vez como mucho en toda la Mac) y caché.
uso: ~/.venvs/mlx-whisper/bin/python transcribir.py <T> [idioma=es] [--local]   (anda con cualquier python3)"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, str(Path(__file__).parent))
from comun import PY_MLX  # noqa: F401  (queda por compatibilidad)
sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
import transcripcion_comun as TC  # noqa: E402


def clave():
    return TC.key_groq()


def groq(audio, idioma):
    d = TC.transcribir(Path(audio), modelo="whisper-large-v3", idioma=idioma)
    if not d["words"]:
        raise RuntimeError("Groq no devolvio palabras")
    return {"text": d["text"], "segments": [{"start": s["start"], "end": s["end"], "text": s["text"]}
                                            for s in d["segments"]],
            "words": [{"word": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in d["words"]],
            "motor": "groq-whisper-large-v3" if d["motor"] == "groq" else f"{d['motor']} whisper-large-v3"}


def local(audio, idioma):
    """mlx-whisper large-v3-turbo (mismos parámetros que antes), por el módulo: candado de la Mac y caché."""
    d = TC.transcribir(Path(audio), modelo="whisper-large-v3-turbo", idioma=idioma, motor="local", temperatura_local=0.0)
    words = [{"word": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3),
              "p": round(w.get("probability", 0), 3)} for w in d["words"]]
    return {"text": d["text"], "segments": [{"start": s["start"], "end": s["end"], "text": s["text"]}
                                            for s in d["segments"]],
            "words": words, "motor": "mlx-whisper-large-v3-turbo"}


if __name__ == "__main__":
    if sys.argv[1] == "--solo-local":
        a, out, idioma = sys.argv[2:5]
        json.dump(local(a, idioma), open(out, "w"), ensure_ascii=False)
        sys.exit(0)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    T = Path(args[0]); idioma = args[1] if len(args) > 1 else "es"
    plan = json.load(open(T / "plan.json")) if (T / "plan.json").exists() else {}
    crudo = T / plan.get("crudo", "crudo/crudo.mp4")
    if not crudo.exists():
        crudo = next((T / "crudo").iterdir())
    with tempfile.TemporaryDirectory() as td:
        audio = f"{td}/voz.wav"      # sin pérdida: el módulo lo manda como FLAC (o en tramos si es largo)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(crudo), "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                        "-acodec", "pcm_s16le", audio], check=True)
        # sin --local: Groq; el módulo cae solo a lo local si no hay clave, la rechazan o hay tope de gasto/cuota
        d = local(audio, idioma) if "--local" in sys.argv else groq(audio, idioma)
    (T / "palabras").mkdir(exist_ok=True)
    json.dump(d, open(T / "palabras/crudo.json", "w"), ensure_ascii=False, indent=1)
    print(f"{T / 'palabras/crudo.json'}: {len(d['words'])} palabras ({d['motor']})")
