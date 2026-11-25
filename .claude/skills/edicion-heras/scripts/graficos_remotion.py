#!/usr/bin/env python3
"""Graficos con Remotion encima del video del motor (29/09/26; prueba del anuncio 06 de Persona).

Antes: REMOTION=1 MUSICA=A python heras.py   -> salida/heras-base-A.mp4 (hablante, subtitulos, audio y los graficos
que Remotion no hace). Este script arma los datos desde el mismo plan (spec.py), renderiza los graficos con el
proyecto de la skill (~/.claude/skills/edicion-heras/remotion) y los superpone.

uso: cd "$T" && python graficos_remotion.py [--musica A] [--premiere]
deja: salida/heras-remotion-A.mp4   el anuncio terminado
      remotion_datos/graficos.json  los datos (se pueden retocar a mano y volver a correr con --solo-render)
      salida/graficos-remotion.mov  con --premiere: la capa de graficos con transparencia (ProRes 4444) para
                                    ponerla arriba de todo en Premiere, con las pistas de graficos nativos apagadas
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
PROYECTO = Path.home() / ".claude/skills/edicion-heras/remotion"
FUENTES = Path.home() / ".claude/skills/edicion-heras/fuentes"


def run(cmd, **kw):
    print("  $", " ".join(str(c) for c in cmd[:6]), "...", flush=True)
    return subprocess.run(cmd, check=True, **kw)


def turno():
    """Relanza este script dentro del turnero del kit (analizar-edicion/kit/turno.sh: 2 renders pesados a la vez en
    toda la Mac). Si ya esta adentro de un lugar o con SIN_TURNO=1, sigue directo (10/10/26)."""
    k = Path.home() / ".claude/skills/analizar-edicion/kit/turno.sh"
    lugar = os.environ.get("TURNO_LUGAR")
    if (lugar and Path(lugar).is_dir()) or os.environ.get("SIN_TURNO") or not k.exists():
        return
    sys.stdout.flush()
    os.execvp("zsh", ["zsh", str(k), sys.executable, *sys.argv])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--musica", default=os.environ.get("MUSICA", "A"))
    ap.add_argument("--premiere", action="store_true")
    ap.add_argument("--solo-render", action="store_true", help="no rearma graficos.json (usa el que hay)")
    ap.add_argument("--solo-datos", action="store_true", help="solo arma graficos.json y el public (no renderiza)")
    ap.add_argument("--premium", action="store_true", help="desenfoque de movimiento, brillo, vineta y grano")
    args = ap.parse_args()
    if not args.solo_datos:
        turno()   # el render espera lugar en el turnero (10/10/26)
    os.environ["MUSICA"] = args.musica

    D = RAIZ / "remotion_datos"
    pub = D / "public"
    (pub / "fuentes").mkdir(parents=True, exist_ok=True)
    (pub / "iconos").mkdir(parents=True, exist_ok=True)
    for f in ("Anton-Regular.ttf", "InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "Poppins-SemiBold.ttf"):
        shutil.copy(FUENTES / f, pub / "fuentes" / f)
    datos = D / "graficos.json"

    if not args.solo_render:
        import heras as Hh
        from remotion_datos import elementos
        ctx = Hh.preparar()

        def copiar_png(nombre, ancho):
            destino = pub / "iconos" / f"{nombre}.png"
            Hh.png(nombre, ancho).save(destino)
            return f"iconos/{nombre}.png"

        els = elementos(ctx, Hh, copiar_png)
        datos.write_text(json.dumps({"duracion": round(ctx["total"], 3), "elementos": els, "subtitulos": [],
                                     "premium": args.premium}, ensure_ascii=False, indent=1))
        print(f"{len(els)} graficos para Remotion, {ctx['total']:.1f} s", flush=True)

    if args.solo_datos:
        return
    if not (PROYECTO / "node_modules").exists():
        run(["npm", "install"], cwd=PROYECTO)
    # Un solo bundle por corrida, aca adentro y borrado al final: cada `remotion render` sobre src/index.ts copia
    # public/ entero a $TMPDIR y si se corta no lo borra (el 30/09/26 llenaron el disco, 74 copias de 419 MB).
    paquete = D / "bundle"
    shutil.rmtree(paquete, ignore_errors=True)
    run(["npx", "remotion", "bundle", "--out-dir", str(paquete), f"--public-dir={pub}"], cwd=PROYECTO)
    comun = [f"--props={datos}", "--concurrency=2"]
    try:
        cuadros = D / "cuadros"
        shutil.rmtree(cuadros, ignore_errors=True)
        run(["npx", "remotion", "render", str(paquete), "Graficos", str(cuadros), "--sequence", "--image-format=png"]
            + comun, cwd=PROYECTO)

        base = RAIZ / "salida" / f"heras-base-{args.musica}.mp4"
        if not base.exists():
            sys.exit(f"falta {base}: correr antes  REMOTION=1 MUSICA={args.musica} python heras.py")
        final = RAIZ / "salida" / f"heras-remotion-{args.musica}.mp4"
        primero = sorted(cuadros.glob("element-*.png"))[0].stem.split("-")[1]   # Remotion rellena segun el total
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(base), "-framerate", "30", "-start_number", "0",
             "-i", str(cuadros / f"element-%0{len(primero)}d.png"), "-filter_complex",
             "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264",
             "-preset", "medium", "-crf", "17", "-c:a", "copy", "-movflags", "+faststart", str(final)])
        print("listo", final, flush=True)

        if args.premiere:
            mov = RAIZ / "salida" / "graficos-remotion.mov"
            run(["npx", "remotion", "render", str(paquete), "Graficos", str(mov), "--codec=prores",
                 "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png"] + comun, cwd=PROYECTO)
            print("capa para Premiere", mov, flush=True)
    finally:
        shutil.rmtree(paquete, ignore_errors=True)


if __name__ == "__main__":
    main()
