"""Shazam sobre el audio completo (con voz) de varios videos, en 3 puntos. Uso: python shazam_crudo.py <video> [...]"""
import asyncio, subprocess, sys, tempfile
from pathlib import Path
from shazamio import Shazam
async def uno(v):
    dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v]))
    sh = Shazam(); res = []
    with tempfile.TemporaryDirectory() as td:
        for t in [dur*f for f in (0.2, 0.5, 0.8)]:
            o = Path(td)/f"{t:.0f}.wav"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{t}","-t","12","-i",v,"-ac","1","-ar","44100",str(o)], check=True)
            try:
                r = await sh.recognize(str(o)); tr = r.get("track")
                res.append(f"{t:5.1f}s: " + (f"{tr['title']} · {tr['subtitle']}" if tr else "sin match"))
            except Exception as e: res.append(f"{t:5.1f}s: error {e}")
            await asyncio.sleep(1)
    print(Path(v).stem, " | ".join(res), flush=True)
async def main():
    for a in sys.argv[1:]: await uno(a)
asyncio.run(main())
