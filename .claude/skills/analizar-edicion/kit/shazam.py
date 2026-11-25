"""Identifica la musica de fondo con Shazam sobre el stem sin voz. Uso: python shazam.py <medidas/stem> [...]"""
import asyncio, subprocess, sys, tempfile, json
from pathlib import Path
from shazamio import Shazam

async def uno(d: Path):
    st = d / "stems"; dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(st/"bass.wav")]))
    sh = Shazam(); res = []
    with tempfile.TemporaryDirectory() as td:
        for t in [max(0, dur*f) for f in (0.15, 0.45, 0.75)]:
            o = Path(td)/f"{t:.0f}.wav"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{t}","-t","12","-i",str(st/"drums.wav"),"-ss",f"{t}","-t","12","-i",str(st/"bass.wav"),"-ss",f"{t}","-t","12","-i",str(st/"other.wav"),
                            "-filter_complex","amix=inputs=3:normalize=0,loudnorm","-ar","44100",str(o)], check=True)
            try:
                r = await sh.recognize(str(o)); tr = r.get("track")
                res.append(f"{t:5.1f}s: " + (f"{tr['title']} · {tr['subtitle']}" if tr else "sin match"))
            except Exception as e:
                res.append(f"{t:5.1f}s: error {e}")
    print(d.name, " | ".join(res))

async def main():
    for a in sys.argv[1:]:
        await uno(Path(a))
asyncio.run(main())
