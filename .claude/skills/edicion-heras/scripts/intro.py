#!/usr/bin/env python3
"""Entrada con IA: el clip de Higgsfield (camara que se aleja de su cara) invertido y acelerado,
para que la camara entre volando al estudio y termine exacto en el primer cuadro real.

uso: python intro.py <video_principal.mp4> <salida.mp4>
"""
import subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent
CLIP = RAIZ / "higgsfield" / "v_hook_alejar.mp4"
REF = RAIZ / "higgsfield" / "cuadro_hook.jpg"
SFX = RAIZ / "audio_lib" / "sfx"
DUR = 1.2          # segundos de entrada
FPS, W, H, SR = 30, 1080, 1920, 48000
TMP = RAIZ / "tmp"


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def main(principal, salida):
    r = run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(CLIP), "-vf", "scale=720:1280", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-"], capture_output=True)
    fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, 1280, 720, 3)[::-1]      # invertido: termina en la cara
    n = int(DUR * FPS)
    idx = np.linspace(0, len(fr) - 1, n).round().astype(int)
    fr = fr[idx].astype(np.float32)
    # igualar color al cuadro real (media y desvio por canal contra el ultimo cuadro)
    ref = np.asarray(Image.open(REF).convert("RGB").resize((720, 1280))).astype(np.float32)
    ult = fr[-1]
    g = ref.reshape(-1, 3).std(0) / (ult.reshape(-1, 3).std(0) + 1e-6)
    o = ref.reshape(-1, 3).mean(0) - ult.reshape(-1, 3).mean(0) * g
    fr = np.clip(fr * g + o, 0, 255).astype(np.uint8)
    TMP.mkdir(exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", "720x1280", "-r", str(FPS), "-i", "-", "-vf", f"scale={W}:{H}:flags=lanczos",
                            # intermedio (se vuelve a codificar abajo): chip de video -q:v 90 >= x264 crf14 (10/10/26)
                            "-c:v", "h264_videotoolbox", "-q:v", "90", "-pix_fmt", "yuv420p", str(TMP / "intro_v.mp4")],
                           stdin=subprocess.PIPE)
    enc.stdin.write(fr.tobytes()); enc.stdin.close(); enc.wait()
    # sonido: riser que termina en el corte + whoosh
    run(["ffmpeg", "-nostdin", "-v", "error", "-y",
         "-ss", "8.87", "-i", str(SFX / "riser_reverso.mp3"), "-i", str(SFX / "whoosh_rapido.mp3"),
         "-filter_complex",
         f"[0:a]atrim=0:{DUR},volume=-3dB[a];[1:a]atrim=0:{DUR},volume=-6dB[b];"
         f"[a][b]amix=inputs=2:normalize=0,apad=whole_dur={DUR},aformat=sample_rates={SR}:channel_layouts=stereo[o]",
         "-map", "[o]", "-t", str(DUR), str(TMP / "intro_a.wav")])
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(TMP / "intro_v.mp4"), "-i", str(TMP / "intro_a.wav"),
         "-i", str(principal), "-filter_complex",
         "[0:v][1:a][2:v][2:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(salida)])
    print("listo", salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
