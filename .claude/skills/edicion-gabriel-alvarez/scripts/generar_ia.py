#!/usr/bin/env python3
"""Genera las imágenes de arriba: una por frase, LITERAL a lo que dice, dibujo blanco sobre negro, siempre el mismo
personaje (plan.PERSONAJE reemplaza {EL} en la escena). Lee imagenes_ia/frases.tsv (n, palabra, frase, escena).
python3 generar_ia.py [semilla ...] [--motor hf|mflux] [--solo 3,5] [--seco]
  --seco         solo muestra los prompts (mirarlos antes de gastar cupo)
  --motor hf     (por defecto) FLUX.1 schnell en el espacio oficial de Hugging Face, gratis, sin cuenta. Cupo de
                 ~2 imágenes; después espera ESPERA s y reintenta hasta MINUTOS (variable de entorno, 45 por defecto).
  --motor mflux  FLUX.1 schnell local (mflux-generate, ~10 GB la primera vez): PEDIR EL OK DE LEANDRO para bajarlo.
                 De a una (pesa como un Whisper: no más de 2 modelos pesados a la vez en la Mac).
  Si no alcanza: Higgsfield, cotizando antes. Pollinations NO (marca de agua, ignora el estilo).
-> imagenes_ia/crudas/<nn>_s<semilla>.png (1088x832; salta las que ya están) + imagenes_ia/prompts.tsv
Semillas por defecto: 11 22 (dos opciones por frase; se elige en la hoja de procesar_ia.py)."""
import csv, json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import plan

API = "https://black-forest-labs-flux-1-schnell.hf.space/gradio_api"
ESTILO = ("black and white illustration, white chalk and ink drawing on a pure black background, clean bold white "
          "linework with soft white hatching for shading, single subject, minimal, lots of empty black space, "
          "high contrast, cinematic, no text, no letters, no words")
EL = getattr(plan, "PERSONAJE", "a slim young man in his twenties with short dark wavy hair, wearing a plain black t-shirt")
DIR = AQUI / "imagenes_ia"
ANCHO, ALTO = 1088, 832


def arg(nombre, defecto=None):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else defecto


def frases():
    with open(DIR / "frases.tsv", newline="") as f:
        return [(int(r["n"]), r["frase"], r["escena"].replace("{EL}", EL)) for r in csv.DictReader(f, delimiter="\t")]


def prompt(escena):
    return f"{escena}. {ESTILO}"


def pedir_hf(p, seed, salida):
    body = json.dumps({"data": [p, seed, False, ANCHO, ALTO, 4]}).encode()
    r = urllib.request.Request(f"{API}/call/infer", body, {"Content-Type": "application/json"})
    eid = json.load(urllib.request.urlopen(r, timeout=60))["event_id"]
    txt = urllib.request.urlopen(f"{API}/call/infer/{eid}", timeout=300).read().decode()
    if "event: complete" not in txt:
        raise RuntimeError(txt[-300:])
    data = json.loads(txt.split("event: complete", 1)[1].split("data:", 1)[1].strip().splitlines()[0])
    tmp = salida.with_suffix(".webp")
    urllib.request.urlretrieve(data[0]["url"], tmp)
    from PIL import Image
    Image.open(tmp).convert("RGB").save(salida)
    tmp.unlink()


def pedir_mflux(p, seed, salida):
    exe = shutil.which("mflux-generate")
    if not exe:
        sys.exit("mflux no está instalado. Pedir el OK de Leandro (~10 GB) y después: uv tool install mflux")
    subprocess.run([exe, "--model", "schnell", "--quantize", "8", "--steps", "4", "--seed", str(seed), "--width",
                    str(ANCHO), "--height", str(ALTO), "--prompt", p, "--output", str(salida)], check=True)


def main():
    motor = arg("--motor", "hf")
    solo = {int(x) for x in arg("--solo", "").split(",") if x}
    sueltos = {arg("--motor"), arg("--solo")}
    semillas = [int(a) for a in sys.argv[1:] if a.isdigit() and a not in sueltos] or [11, 22]
    lista = [f for f in frases() if not solo or f[0] in solo]
    if "--seco" in sys.argv:
        for n, frase, escena in lista:
            print(f"{n:02d} «{frase}»\n   {prompt(escena)}")
        return
    pedir = pedir_mflux if motor == "mflux" else pedir_hf
    (DIR / "crudas").mkdir(parents=True, exist_ok=True)
    ESPERA, HASTA = 300, time.time() + float(os.environ.get("MINUTOS", "45")) * 60
    filas = []
    for seed in semillas:
        for n, frase, escena in lista:
            out = DIR / f"crudas/{n:02d}_s{seed}.png"
            estado = "ya estaba"
            while not out.exists():
                try:
                    t = time.time(); pedir(prompt(escena), seed, out)
                    estado = "generada"; print(f"ok {out.name} {time.time() - t:.0f} s", flush=True)
                except SystemExit:
                    raise
                except Exception as e:
                    print(f"error {out.name} {time.strftime('%H:%M')}: {str(e)[:80]!r}", flush=True)
                    if motor != "hf" or time.time() + ESPERA > HASTA:
                        estado = "NO generada"; break
                    time.sleep(ESPERA)
            filas.append((n, frase, seed, estado, motor, prompt(escena)))
            if motor == "hf" and estado == "generada":
                time.sleep(6)
    with open(DIR / "prompts.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["n", "frase", "semilla", "estado", "motor", "prompt"])
        w.writerows(filas)
    print("->", DIR / "prompts.tsv", "· después: python3 procesar_ia.py")


if __name__ == "__main__":
    main()
