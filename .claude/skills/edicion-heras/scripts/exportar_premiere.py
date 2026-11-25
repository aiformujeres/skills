#!/usr/bin/env python3
"""Exporta secuencias de Premiere una por una a MP4 (H.264, igual que la fuente) y deja el audio a -14 LUFS con techo
de -1,5 dB, como el render de Python (tanda de 10 videos, 29/09/26).

uso: python3 exportar_premiere.py <carpeta_destino> "<secuencia 1>" ["<secuencia 2>" ...]
     python3 exportar_premiere.py <carpeta_destino> --todas        (todas las del proyecto abierto)
Premiere exporta a una carpeta temporal del disco interno (el Kingston escribe lento) y ffmpeg deja el final en
<carpeta_destino>/<secuencia>.mp4 (video copiado, audio llevado a -14 LUFS + limitador). Exporta lo que suena: pistas
silenciadas (musica B en A3) no entran.
"""
import json, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from premiere_lote import Conector, texto, esperar_puente  # noqa: E402

PRESET = ("/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/MediaIO/systempresets/"
          "4E49434B_48323634/01 - Match Source - High bitrate.epr")
TMP = Path.home() / "Movies" / "premiere_export_tmp"


def estable(p, seg=6):
    """El archivo existe y no crece hace `seg` segundos."""
    if not p.exists(): return False
    a = p.stat().st_size; time.sleep(seg)
    return p.exists() and p.stat().st_size == a and a > 0


def main(destino, nombres):
    destino = Path(destino).expanduser(); destino.mkdir(parents=True, exist_ok=True); TMP.mkdir(parents=True, exist_ok=True)
    c = Conector()
    r = c.js("var o=[]; for(var i=0;i<app.project.sequences.numSequences;i++){var s=app.project.sequences[i];"
             " o.push({n:String(s.name), id:String(s.sequenceID)});} return JSON.stringify(o);")
    lista = r if isinstance(r, list) else json.loads(r if isinstance(r, str) else r.get("result", "[]"))
    ids = {s["n"]: s["id"] for s in lista}
    if nombres == ["--todas"]:
        nombres = sorted(n for n in ids if n[:2].isdigit())
    for n in nombres:
        if n not in ids: print("no existe:", n); continue
        crudo = TMP / f"{n}.mp4"; final = destino / f"{n}.mp4"
        if crudo.exists(): crudo.unlink()
        t0 = time.time()
        # exportAsMediaDirect exporta dentro de Premiere (export_sequence del conector manda a Media Encoder, que en
        # una Mac de 8 GB no llego a abrir). Bloquea el puente mientras dura: la llamada corta a los 45 s y se espera
        # a que el archivo deje de crecer.
        r = c.js(f"var s=null; for(var i=0;i<app.project.sequences.numSequences;i++){{if(app.project.sequences[i].sequenceID=={json.dumps(ids[n])}) s=app.project.sequences[i];}}"
                 f" app.project.openSequence(s.sequenceID); var r=s.exportAsMediaDirect({json.dumps(str(crudo))}, {json.dumps(PRESET)}, app.encoder.ENCODE_ENTIRE);"
                 " return 'export '+r;", timeout=900)
        print(n, "export:", json.dumps(r, ensure_ascii=False)[:200], flush=True)
        while not estable(crudo):
            if time.time() - t0 > 1200: print("no termino", n); break
            time.sleep(4)
        esperar_puente(print, 300)
        # ganancia lineal hasta -14 LUFS y el mismo limitador que heras.py (sin loudnorm dinamico: no bombea)
        med = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(crudo), "-map", "0:a", "-af", "ebur128",
                              "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(med.rsplit("I:", 1)[1].split("LUFS")[0])
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(crudo), "-map", "0:v", "-map", "0:a",
                        "-c:v", "copy", "-af", f"volume={-14.0 - lufs:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)], check=True)
        dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)],
                             capture_output=True, text=True).stdout.strip()
        print(f"listo {n} (mezcla a {lufs:.1f} LUFS) -> {final} ({float(dur):.1f} s, {final.stat().st_size / 1e6:.0f} MB, {time.time() - t0:.0f} s)", flush=True)
    c.p.kill()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
