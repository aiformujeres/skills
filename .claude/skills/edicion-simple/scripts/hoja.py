#!/usr/bin/env python3
"""Hoja para juzgar una tanda de edición simple de un vistazo: por clip, 5 cuadros verticales (1 s con el título, justo
después del título, la mitad, el último segundo de voz y la placa final), con el nombre, el color, la música y el hook. Una sola imagen para toda la tanda.

uso: python3 hoja.py <carpeta de salida> [salida.jpg]
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SK = Path(__file__).resolve().parent.parent
CW, CH = 216, 384


def cuadro(mp4, t):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t):.2f}", "-i", str(mp4), "-frames:v",
                        "1", "-vf", f"scale={CW}:{CH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return Image.frombytes("RGB", (CW, CH), r.stdout) if len(r.stdout) == CW * CH * 3 else Image.new("RGB", (CW, CH))


def dur(mp4):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(mp4)], capture_output=True, text=True).stdout)


def main():
    car = Path(sys.argv[1]).expanduser()
    dest = Path(sys.argv[2]) if len(sys.argv) > 2 else car / "_trabajo" / "hoja.jpg"
    vids = sorted(p for p in car.glob("*.mp4"))
    fnt = ImageFont.truetype(str(SK / "fuentes/Poppins-SemiBold.ttf"), 15)
    alto_txt = 46
    hoja = Image.new("RGB", (CW * 5 + 60, (CH + alto_txt) * len(vids) + 10), (24, 24, 24))
    d = ImageDraw.Draw(hoja)
    for i, v in enumerate(vids):
        n = v.name[:2]
        dj = car / "_trabajo" / n / "datos.json"
        dt = json.load(open(dj)) if dj.exists() else {}
        T, hs = dur(v), dt.get("hook_s", 3.0)
        y = 5 + i * (CH + alto_txt)
        d.text((10, y + 2), f"{v.stem[:44]}  ·  {T:.1f} s  ·  hook {hs:.1f} s «{' / '.join(dt.get('hook', []))}»",
               font=fnt, fill=(235, 235, 235))
        d.text((10, y + 22), f"color {dt.get('color', '?')}  ·  música {dt.get('musica', '-')}", font=fnt,
               fill=tuple(int(dt.get("color", "#888888")[k:k + 2], 16) for k in (1, 3, 5)))
        voz = dt.get("dur", T)
        for j, t in enumerate([1.0, hs + 0.4, voz / 2, voz - 1.0, T - 1.5]):
            hoja.paste(cuadro(v, t), (10 + j * (CW + 10), y + alto_txt))
    dest.parent.mkdir(parents=True, exist_ok=True)
    hoja.save(dest, quality=85)
    print(dest)


if __name__ == "__main__":
    main()
