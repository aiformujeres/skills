#!/usr/bin/env python3
"""Paso 1 de edicion-yt-entrevista: arma <T> con la forma de edicion-youtube y el MAESTRO de la llamada.

El maestro es UN solo video (crudo/maestro.mov, 3840x1080 a la cadencia de la cámara de Manu o de la galería) con la cámara de Manu a la izquierda
(x 0-1920) y la del invitado a la derecha (x 1920-3840), y delante el intro de Manu a cámara (a la izquierda, derecha
negra). Así cortar.py / control_cortes.py de edicion-youtube cortan las dos cámaras y el audio con UN solo plan, y
Remotion recorta cada cámara con su caja (crudo/maestro.json). Nada de editar 2 líneas de tiempo a mano.

Entradas (elegir una forma):
  A) 2 grabaciones separadas (lo ideal: Riverside, o Zoom con "grabar video por separado"):
     python3 preparar.py <T> --manu M.mp4 --invitado I.mp4 [--intro N.mp4] [--audio mezcla|manu|invitado|<archivo>]
     Sincroniza por audio (correlación de la envolvente, primeros 10 min) contra la de Manu.
  B) Zoom en galería (1 video con las 2 ventanas):
     python3 preparar.py <T> --galeria G.mp4 --caja-manu x,y,w,h --caja-invitado x,y,w,h [--intro N.mp4]
     Cajas en px del video de galería, solo la imagen de la cámara (sin nombre de Zoom ni bordes). Medirlas con un
     cuadro (ffmpeg -ss 60 -i G.mp4 -frames:v 1 g.png) antes.
  C) Maestro ya armado (la prueba con la referencia):
     python3 preparar.py <T> --maestro V.mp4 --cajas cajas.json
--audio (A): "mezcla" (por defecto) suma las 2 pistas: sirve si cada una tiene solo su micrófono (Riverside). Si cada
grabación trae la llamada entera (las 2 voces), usar "manu" para no duplicar voces. Un archivo = audio aparte, que también
se sincroniza.
Deja: crudo/maestro.mov, crudo/maestro.json (cajas, intro_hasta), crudo/quien.json (quién habla cada 0,1 s, solo con
pistas separadas), plan.json (cortes), plan.py, proyecto/ (Remotion), palabras/ tmp/ salida/.
Si una entrada es HDR la pasa a SDR (comun.sdr) y avisa. Nunca pisa plan.json, plan.py ni proyecto/src."""
import argparse, json, shutil, subprocess, sys
from pathlib import Path
import numpy as np

SK = Path.home() / ".claude/skills/edicion-yt-entrevista"
sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

NM = Path.home() / ".claude/skills/edicion-heras/remotion/node_modules"
FPS, SR = 30, 48000          # FPS se pisa con la cadencia del crudo (cps()): nunca 30 fijo (Leandro 19/10/26)
NORMALES = ["24000/1001", "24", "25", "30000/1001", "30"]
W, H = 1920, 1080

ap = argparse.ArgumentParser()
ap.add_argument("T")
ap.add_argument("--manu"); ap.add_argument("--invitado"); ap.add_argument("--intro"); ap.add_argument("--audio", default="mezcla")
ap.add_argument("--galeria"); ap.add_argument("--caja-manu"); ap.add_argument("--caja-invitado")
ap.add_argument("--maestro"); ap.add_argument("--cajas")
a = ap.parse_args()
T = Path(a.T).expanduser().resolve()
for d in ("crudo", "palabras", "tmp", "salida/para ver en el celular", "proyecto/src", "proyecto/public/media"):
    (T / d).mkdir(parents=True, exist_ok=True)
P = T / "proyecto"


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def dur(v):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)]))


def sdr(v, nombre):
    """HDR -> SDR bt709 (17/10/26): sin esto la cara sale lavada."""
    v = Path(v).expanduser().resolve()
    inf = B.info(v)
    if inf.get("hdr"):
        print(f"AVISO: {v.name} vino en HDR ({inf.get('color_transfer')}): se pasa a SDR. Avisarle a Leandro.")
        return Path(B.sdr(v, T / "crudo" / f"{nombre}_sdr.mov"))
    return v


def envolvente(v, desde=0.0, largo=600.0, sr=8000):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(desde), "-t", str(largo), "-i", str(v),
                                      "-map", "0:a:0", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    n = sr // 100                                                  # 10 ms
    e = np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, 1) + 1e-9)
    e = np.log10(e); return (e - e.mean()) / (e.std() + 1e-9)


def desfase(ref, otro):
    """segundos que hay que SALTEAR al inicio de 'otro' para que quede alineado con 'ref' (negativo: otro empieza después)"""
    r, o = envolvente(ref), envolvente(otro)
    n = 1 << int(np.ceil(np.log2(len(r) + len(o))))
    c = np.fft.irfft(np.fft.rfft(o, n) * np.conj(np.fft.rfft(r, n)), n)
    k = int(np.argmax(c)); k = k - n if k > n // 2 else k
    pico = c.max() / (np.sqrt((r ** 2).sum() * (o ** 2).sum()) + 1e-9)
    if pico < 0.2:
        print(f"AVISO: la sincronía de {Path(otro).name} es dudosa (correlación {pico:.2f}): revisar a ojo (aplauso al inicio).")
    return k / 100


def cps(v):
    """cadencia de un video: la media (Zoom graba con cadencia variable) llevada a la normal más cercana (23,976, 24,
    25, 29,97, 30); 50/60 quedan a la mitad. Un crudo a 24 o 25 llevado a 30 repite 1 cuadro de cada 4-5: tirones."""
    from fractions import Fraction
    r = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=avg_frame_rate,r_frame_rate", "-of", "csv=p=0", str(v)]).decode().strip().split(",")
    f = next((Fraction(x) for x in r[::-1] if x and not x.startswith("0")), Fraction(30))
    f = f / 2 if f > 31 else f
    return min(NORMALES, key=lambda x: abs(float(Fraction(x)) - float(f)))


def cubrir(i, x=None):
    """filtro: escala a cubrir 1920x1080 (recorta lo que sobra, centrado) a la cadencia FPS del crudo"""
    c = f"crop={x[2]}:{x[3]}:{x[0]}:{x[1]}," if x else ""
    return f"[{i}:v]{c}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p"


cajas = {"ancho": 2 * W, "alto": H, "intro": None, "intro_hasta": 0.0,
         "manu": [0, 0, W, H], "invitado": [W, 0, W, H]}
maestro = T / "crudo/maestro.mov"
ENC = ["-c:v", "h264_videotoolbox", "-q:v", "80", "-g", "15", "-c:a", "pcm_s24le", "-ar", str(SR), "-ac", "2"]

if a.maestro:                                                      # C) ya armado
    m = Path(a.maestro).expanduser().resolve()
    if maestro.exists() or maestro.is_symlink():
        maestro.unlink()
    maestro = T / ("crudo/maestro" + m.suffix.lower()); maestro.exists() or maestro.symlink_to(m)
    cajas = json.load(open(a.cajas))
elif a.galeria or (a.manu and a.invitado):
    if maestro.exists():
        print(f"ya está {maestro} (borrarlo para rehacerlo)")
    else:
        llamada = T / "tmp/llamada.mov"
        quien = None
        if a.galeria:                                              # B) galería de Zoom
            g = sdr(a.galeria, "galeria")
            FPS = cps(g); print(f"cadencia: {FPS} (la de la galería)")
            cm, ci = [list(map(int, s.split(","))) for s in (a.caja_manu, a.caja_invitado)]
            ff("-i", g, "-filter_complex", f"{cubrir(0, cm)}[m];{cubrir(0, ci)}[i];[m][i]hstack=2[v]",
               "-map", "[v]", "-map", "0:a:0", *ENC, llamada)
        else:                                                      # A) 2 grabaciones
            m, i = sdr(a.manu, "manu"), sdr(a.invitado, "invitado")
            FPS = cps(m); print(f"cadencia: {FPS} (la de la cámara de Manu)")
            if cps(i) != FPS:
                print(f"AVISO: el invitado viene a {cps(i)} cps y Manu a {FPS}: el invitado se convierte (puede ir a tirones)")
            di = desfase(m, i)
            ext = a.audio not in ("mezcla", "manu", "invitado")
            da = desfase(m, Path(a.audio).expanduser()) if ext else 0.0
            print(f"sincronía: invitado {di:+.2f} s" + (f", audio {da:+.2f} s" if ext else ""))
            ini = max(0.0, di, da)                                 # todos arrancan cuando ya están los 3
            larg = min(dur(m) - ini, dur(i) - (ini - di)) - 0.1
            ins = ["-ss", f"{ini:.3f}", "-t", f"{larg:.3f}", "-i", m, "-ss", f"{ini - di:.3f}", "-t", f"{larg:.3f}", "-i", i]
            if ext:
                ins += ["-ss", f"{ini - da:.3f}", "-t", f"{larg:.3f}", "-i", Path(a.audio).expanduser()]
            au = {"mezcla": "[0:a:0][1:a:0]amix=2:normalize=0[a]", "manu": "[0:a:0]anull[a]",
                  "invitado": "[1:a:0]anull[a]"}.get(a.audio, "[2:a:0]anull[a]")
            ff(*ins, "-filter_complex", f"{cubrir(0)}[m];{cubrir(1)}[i];[m][i]hstack=2[v];{au}",
               "-map", "[v]", "-map", "[a]", *ENC, llamada)
            # quién habla: nivel de cada pista cada 0,1 s (sirve si cada pista tiene solo su micrófono)
            niv = []
            for k, (v, d0) in enumerate(((m, ini), (i, ini - di))):
                e = envolvente(v, d0, larg)
                niv.append([round(float(z), 2) for z in e[: len(e) // 10 * 10].reshape(-1, 10).mean(1)])
            quien = {"paso": 0.1, "manu": niv[0], "invitado": niv[1]}
        if a.intro:                                                # intro a la izquierda, derecha negra, y la llamada detrás
            n = sdr(a.intro, "intro")
            if cps(n) != FPS:
                print(f"AVISO: el intro viene a {cps(n)} cps y la llamada a {FPS}: el intro se convierte. Pedirle a Manu "
                      f"que grabe el intro a la misma cadencia que la llamada.")
            cajas["intro"], cajas["intro_hasta"] = [0, 0, W, H], round(dur(n), 3)
            ff("-i", n, "-i", llamada, "-filter_complex",
               f"{cubrir(0)},pad={2 * W}:{H}:0:0:black[n];[0:a:0]aresample={SR},aformat=channel_layouts=stereo[na];"
               f"[1:a:0]aresample={SR},aformat=channel_layouts=stereo[la];[n][na][1:v][la]concat=n=2:v=1:a=1[v][a]",
               "-map", "[v]", "-map", "[a]", *ENC, maestro)
            llamada.unlink()
        else:
            llamada.rename(maestro)
        if quien:
            quien["desde"] = cajas["intro_hasta"]
            json.dump(quien, open(T / "crudo/quien.json", "w"))
else:
    sys.exit("uso: preparar.py <T> --manu M --invitado I [--intro N]  |  --galeria G --caja-manu .. --caja-invitado ..  |  --maestro V --cajas c.json")

if not (T / "crudo/maestro.json").exists() or a.maestro:
    json.dump(cajas, open(T / "crudo/maestro.json", "w"), indent=1)

# proyecto Remotion (nunca pisa lo retocado) + plan
for f in [*(SK / "remotion").glob("*.json"), SK / "remotion/remotion.config.ts"]:
    (P / f.name).exists() or shutil.copy(f, P / f.name)
for f in (SK / "remotion/src").glob("*.ts*"):
    (P / "src" / f.name).exists() or shutil.copy(f, P / "src" / f.name)
(P / "public/fuentes").exists() or shutil.copytree(SK / "remotion/public/fuentes", P / "public/fuentes")
(P / "node_modules").exists() or (P / "node_modules").symlink_to(NM)
(T / "plan.py").exists() or shutil.copy(SK / "scripts/plan_ejemplo.py", T / "plan.py")
if not (T / "plan.json").exists():
    pj = json.load(open(SK / "scripts/plan_cortes_ejemplo.json"))
    pj["crudo"] = str(maestro.relative_to(T))
    json.dump(pj, open(T / "plan.json", "w"), indent=1, ensure_ascii=False)
print(f"listo: {T}\n  maestro: {maestro.name} ({dur(maestro):.1f} s), intro hasta {cajas['intro_hasta']} s"
      f"\n  siguiente: transcribir.py (Groq), plan.json (cortes), cortar.py + control_cortes.py, plan.py")
