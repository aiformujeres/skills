#!/usr/bin/env python3
"""Palabras del corte con Whisper local (small, tiempos finos, con candado de la Mac) en vez de Groq.
uso: ~/.local/share/demucs-venv/bin/python palabras_local.py <T> [carpeta=escenas]
Es base.palabras() de edicion-casaubon tal cual (ataque, corte de toma, texto de <T>/tmp/palabras_salida.json, ajustes a
mano), solo que llama a palabras.py con --local. Se usa cuando Groq está al tope (brief 19/10/26) o sin red.
--json <voz.json>: usa esa transcripción (formato de palabras.py) en vez de transcribir. Ej.: la de large-v3 que deja
palabras.py --groq cuando cae al respaldo mlx (19/10/26: small se comió "lado de tu vida, en algún" y "bullying").
"""
import subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/edicion-casaubon/scripts"))
import base  # noqa: E402

_run = subprocess.run


JS = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
if JS:
    i = sys.argv.index("--json"); del sys.argv[i:i + 2]


def run_local(cmd, *a, **k):
    if isinstance(cmd, list) and any(str(x).endswith("palabras.py") for x in cmd):
        if JS:   # cmd = [py, palabras.py, --groq, <carpeta>, <voz.wav>]
            d = Path(cmd[cmd.index("--groq") + 1]); d.mkdir(parents=True, exist_ok=True)
            __import__("shutil").copy(JS, d / "voz.json")
            return subprocess.CompletedProcess(cmd, 0)
        cmd = ["--local" if x == "--groq" else x for x in cmd]
    return _run(cmd, *a, **k)


base.subprocess.run = run_local
T = Path(sys.argv[1]).resolve()
base.palabras(T / (sys.argv[2] if len(sys.argv) > 2 else "escenas"), T)
