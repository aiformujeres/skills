"""Carga el config.py de un proyecto estilo Mateo para los scripts de auditar (se quedan en la skill, no se copian).
Proyecto: `--proyecto <carpeta>`; si no, la carpeta actual (vale correr desde <proyecto>/ o desde <proyecto>/trabajo/).
Devuelve el módulo comun del proyecto (DESFASE, VOZ, TMP, FPS, SALIDA, ...), la carpeta de salida del control
(<proyecto>/control/cortes/<VERSION>/) y los argumentos que quedan."""
import sys
from pathlib import Path

PYW = Path.home() / ".local/share/whisper-venv/bin/python"     # Whisper MLX


def cargar(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    p = None
    if "--proyecto" in argv:
        k = argv.index("--proyecto"); p = Path(argv[k + 1]).expanduser().resolve(); del argv[k:k + 2]
    else:
        c = Path.cwd()
        p = c.parent if (c / "config.py").exists() else c
    t = p / "trabajo"
    if not (t / "config.py").exists():
        sys.exit(f"no encuentro {t / 'config.py'}: pasá --proyecto <carpeta del proyecto> (la que tiene trabajo/)")
    sys.path.insert(0, str(t))
    import comun
    out = p / "control" / "cortes" / comun.C.VERSION
    out.mkdir(parents=True, exist_ok=True)
    return comun, out, argv
