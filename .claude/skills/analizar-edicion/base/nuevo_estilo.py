#!/usr/bin/env python3
"""Arma una skill de estilo nuevo desde la plantilla de la base común.

uso: python3 nuevo_estilo.py <nombre> --creador "Nombre del creador" [--formato 9x16|16x9]
     -> ~/.claude/skills/edicion-<nombre>/ (nunca pisa una skill que ya existe)
     --formato 9x16 (por defecto): vertical, copia `plantilla/` (Reels/anuncios, motor de Heras).
     --formato 16x9: YouTube horizontal, copia `plantilla-16x9/` (corte de edicion-youtube, 1920x1080).

Copia `plantilla/`, reemplaza __NOMBRE__, __CREADOR__ y __FECHA__, y suma las fuentes Poppins de Tiago.
Después: completar SKILL.md, estilo.json y referencia/estilo.md con el análisis, y los recursos firma en Estilo.tsx.
"""
import argparse, datetime, re, shutil, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PLANTILLA = AQUI / "plantilla"
PLANTILLAS = {"9x16": PLANTILLA, "16x9": AQUI / "plantilla-16x9"}
SKILLS = Path.home() / ".claude/skills"
FUENTES = SKILLS / "edicion-tiago/remotion/public/fuentes"
TEXTO = {".md", ".json", ".ts", ".tsx", ".py", ".sh"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("nombre", help="en minúsculas, sin espacios (ej. gael)")
    p.add_argument("--creador", required=True)
    p.add_argument("--formato", choices=sorted(PLANTILLAS), default="9x16",
                   help="9x16 vertical (por defecto) o 16x9 YouTube horizontal")
    a = p.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.nombre):
        sys.exit("nombre: solo minúsculas, números y guiones")
    destino = SKILLS / f"edicion-{a.nombre}"
    if destino.exists():
        sys.exit(f"ya existe {destino}: no se pisa")

    shutil.copytree(PLANTILLAS[a.formato], destino)
    cambios = {"__NOMBRE__": a.nombre, "__CREADOR__": a.creador,
               "__FECHA__": datetime.date.today().isoformat()}
    for f in destino.rglob("*"):
        if f.is_file() and f.suffix in TEXTO:
            t = f.read_text()
            for k, v in cambios.items():
                t = t.replace(k, v)
            f.write_text(t)
    for f in (destino / "scripts").glob("*.sh"):
        f.chmod(0o755)

    fu = destino / "remotion/public/fuentes"
    fu.mkdir(parents=True, exist_ok=True)
    for n in ("Poppins-Bold.ttf", "Poppins-SemiBold.ttf"):
        shutil.copy2(FUENTES / n, fu / n)

    quedan = [str(f.relative_to(destino)) for f in destino.rglob("*")
              if f.is_file() and f.suffix in TEXTO and re.search(r"__(NOMBRE|CREADOR|FECHA)__", f.read_text())]
    if quedan:
        sys.exit(f"quedaron marcadores sin reemplazar en: {quedan}")
    print(f"listo: {destino} (formato {a.formato})")
    print("falta: SKILL.md (description y 'Lo propio'), estilo.json ('cambios'), referencia/estilo.md, "
          "recursos firma en remotion/src/Estilo.tsx")


if __name__ == "__main__":
    main()
