#!/usr/bin/env python3
"""Arma la carpeta de un video estilo Gabriel Álvarez y su trabajo/config.py.
python3 nuevo.py --carpeta "<cliente>/03-produccion/AAAA-MM-DD <Cliente> estilo Gabriel" --crudo video.MOV \\
    [--voz audio.m4a] --cliente Leandro --tema "Recaida y accion" [--musica <id> --desde 3.97] [--fecha AAAA-MM-DD]
    [--actualizar]
Crea <carpeta>/{crudo, trabajo/{tmp,palabras,fuentes,imagenes_ia/{crudas,listas}}, control, salida}; enlaza el crudo
y la voz en crudo/ (no mueve ni copia); mide fps, tamaño, HDR y rotación; con --voz mide el DESFASE por correlación
(función de edicion-mateo/nuevo.py); escribe trabajo/config.py; copia los scripts de la skill, cortar.py y la
plantilla de tomas de edicion-mateo, la fuente Poppins y las plantillas plan.py e imagenes_ia/frases.tsv.
Lo que ya existe no se pisa, salvo los scripts con --actualizar (config.py, tomas.py, plan.py y frases.tsv nunca)."""
import argparse, datetime, json, os, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent
MATEO = Path.home() / ".claude/skills/edicion-mateo/scripts"
sys.path.insert(0, str(MATEO))
from nuevo import probe, desfase, enlazar          # noqa: E402  (reusa lo de Mateo: medir crudo, desfase, enlazar)

PROPIOS = ["comun.py", "transcribir.py", "pausas.py", "borrador_plan.py", "render.py", "mezcla.py", "celular.sh",
           "generar_ia.py", "procesar_ia.py", "contraste.py", "groq_control.py"]
DE_MATEO = ["cortar.py"]                           # corte por palabras + bordes por energía (lee tomas.py y comun.py)


def color_crudo(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer,pix_fmt:stream_side_data=rotation", "-of", "default=nw=1", str(p)],
                       capture_output=True, text=True).stdout
    info = dict(x.split("=", 1) for x in r.splitlines() if "=" in x)
    rot = int(float(info.get("rotation", "0") or 0))
    return info.get("color_transfer", ""), info.get("pix_fmt", ""), rot


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--carpeta", required=True)
    ap.add_argument("--crudo", required=True)
    ap.add_argument("--voz")
    ap.add_argument("--cliente", required=True)
    ap.add_argument("--tema", required=True)
    ap.add_argument("--musica", default="mixkit-yoga-tune-325")
    ap.add_argument("--desde", type=float, default=0.0)
    ap.add_argument("--fecha", default=datetime.date.today().isoformat())
    ap.add_argument("--actualizar", action="store_true", help="vuelve a copiar los scripts (no config/tomas/plan/frases)")
    a = ap.parse_args()

    P = Path(a.carpeta).expanduser().resolve()
    for d in ("crudo", "trabajo/tmp", "trabajo/palabras", "trabajo/fuentes", "trabajo/imagenes_ia/crudas",
              "trabajo/imagenes_ia/listas", "control", "salida"):
        (P / d).mkdir(parents=True, exist_ok=True)
    T = P / "trabajo"
    crudo = enlazar(a.crudo, P / "crudo")
    w, h, num, den = probe(P / "crudo" / crudo)
    trc, pix, rot = color_crudo(P / "crudo" / crudo)
    hdr = trc in ("arib-std-b67", "smpte2084")
    print(f"crudo: {crudo}  {w}x{h}  {num}/{den} = {num / den:.3f} cps  color_transfer={trc or '?'} {pix} rot={rot}")
    if hdr:
        print("OJO: crudo HDR -> HDR = True en config.py (el render lo pasa a SDR con VideoToolbox). Avisarle a Leandro.")
    if (w, h) != (1080, 1920):
        print(f"OJO: el crudo es {w}x{h}; el render lo escala a 1080x1920 (revisar VENTANA_Y y CENTRO_MORAL en plan.py)")
    if a.voz:
        voz = enlazar(a.voz, P / "crudo")
        D, q = desfase(P / "crudo" / crudo, P / "crudo" / voz)
        print(f"DESFASE {D} s (audio aparte = cámara + DESFASE; correlación {q:.2f}{' BAJA: medir a mano' if q < 0.2 else ''})")
        voz_rel = f"../crudo/{voz}"
    else:
        D, voz_rel = 0.0, f"../crudo/{crudo}"

    cfg = T / "config.py"
    if cfg.exists():
        print("config.py ya existe: no se toca. Medido:", dict(CRUDO=crudo, DESFASE=D, FPS=f"{num}/{den}", HDR=hdr))
    else:
        s = (SKILL / "config_plantilla.py").read_text()
        for k, v in dict(CLIENTE=a.cliente, TEMA=a.tema, FECHA=a.fecha, CRUDO=f"../crudo/{crudo}", VOZ=voz_rel,
                         DESFASE=D, FPS_NUM=num, FPS_DEN=den, HDR=hdr, ROTACION=rot, MUSICA=a.musica,
                         MUSICA_DESDE=a.desde).items():
            s = s.replace("{" + k + "}", str(v))
        cfg.write_text(s)
        print("->", cfg)
    for src, dest in ((SKILL / "plan_plantilla.py", T / "plan.py"), (MATEO / "tomas_plantilla.py", T / "tomas.py"),
                      (SKILL / "frases_plantilla.tsv", T / "imagenes_ia/frases.tsv")):
        if not dest.exists():
            shutil.copyfile(src, dest)
    for f in PROPIOS:
        if a.actualizar or not (T / f).exists():
            shutil.copy2(SKILL / f, T / f)
    for f in DE_MATEO:
        if a.actualizar or not (T / f).exists():
            shutil.copy2(MATEO / f, T / f)
    for f in (SKILL / "fuentes").glob("*.ttf"):
        if not (T / "fuentes" / f.name).exists():
            shutil.copy2(f, T / "fuentes" / f.name)
    print("scripts en", T)
    print("siguiente: cd", repr(str(T)), "&& python3 transcribir.py")


if __name__ == "__main__":
    main()
