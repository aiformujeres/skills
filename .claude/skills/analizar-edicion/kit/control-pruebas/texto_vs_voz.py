"""Palabra en pantalla contra la voz que suena en el video final. Solo palabras con silencio antes (donde el ataque se
puede medir sin ambigüedad): ataque = primer bloque de 5 ms que pasa el piso + 15 dB en la voz ya retrasada como en la
mezcla final (+53 ms medidos por correlación)."""
import json, subprocess
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[3]
SR = 48000
VOZ = Path.home() / "Downloads/Prueba tiempos de corte - anuncio 06 2026-09-29/tmp/voz.wav"
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(VOZ), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True).stdout, np.float32)
LAG = json.load(open("sonido.json"))["desfase_voz_ms"] / 1000
H = 240
e = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), H)) / H); db = 20 * np.log10(e + 1e-7)   # bloques de 5 ms
s = (P / "remotion/src/datos_v4.ts").read_text()
SH = json.loads(s[s.index("SHOTS_F: any[] = ") + 17:].rstrip().rstrip(";"))
pal = set()
for sh in SH:
    bl = sh["bloques"] + (sh["extra"].get("hook") or {}).get("bloques", [])
    for b in bl:
        for l in b["lineas"]:
            for w in l:
                if not w.get("contador"): pal.add((w["t"], w["texto"]))
res = []
for t, w in sorted(pal):
    j = int(t * SR / H)
    antes, despues = db[j - 24:j - 4], db[j:j + 20]          # 100 ms antes (dejando 20 ms) y 100 ms después
    if len(antes) < 20 or np.percentile(antes, 80) > np.percentile(despues, 80) - 15:
        continue
    piso = np.percentile(db[j - 30:j - 4], 50)
    k = j - 12 + int(np.argmax(db[j - 12:j + 24] > piso + 15))
    ataque_final = k * H / SR + LAG
    aparece = round(t * 24) / 24
    res.append({"texto": w, "t_plan": t, "aparece": round(aparece, 3), "ataque_voz_final": round(ataque_final, 3),
                "texto_antes_de_la_voz_ms": round((ataque_final - aparece) * 1000)})
d = np.array([r["texto_antes_de_la_voz_ms"] for r in res])
print(f"{len(res)} palabras con silencio antes | el texto aparece antes que la voz: mediana {np.median(d):.0f} ms "
      f"(p10 {np.percentile(d, 10):.0f}, p90 {np.percentile(d, 90):.0f}); antes por 40 ms o más: {np.mean(d >= 40) * 100:.0f} %; "
      f"después de la voz: {np.mean(d < 0) * 100:.0f} %")
an = [(t + LAG) * 1000 - round(t * 24) / 24 * 1000 for t, _ in pal]
print(f"todas las palabras ({len(an)}), cuenta directa (t del plan + {LAG*1000:.0f} ms - cuadro de aparición): mediana {np.median(an):.0f} ms, "
      f"rango {min(an):.0f} a {max(an):.0f}")
json.dump(res, open("texto_vs_voz.json", "w"), indent=1)
for r in res[:12]: print("  ", r)
