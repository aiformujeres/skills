#!/usr/bin/env python3
"""Control de edicion-yt-entrevista: que dentro de las tarjetas solo se vea la cámara (juez 19/10/26).
Mide el brillo medio de cada tarjeta cuadro a cuadro en la salida y marca saltos bruscos DENTRO de un plano doble o
solo: es algo ajeno que se coló en la caja (placa o stock de la referencia, la galería de Zoom que se reacomoda, una
pantalla compartida, la barra de Zoom). Los cortes de voz de la misma cámara casi no cambian el brillo: no saltan.
uso: python3 revisar_tarjetas.py <T> <salida.mp4>     sale 1 si hay saltos (no se muestra hasta arreglarlo:
     mover el "c" del plano al cuadro limpio, usar "congelar" o achicar la caja)."""
import json, subprocess, sys
from pathlib import Path

SALTO = 18          # diferencia de brillo medio (0-255) entre dos cuadros seguidos que ya es otra imagen
# zona de cada tarjeta (= Estilo.tsx), sin los 150 px de abajo (rótulo) ni 20 px de borde
ZONAS = {"doble": {"manu": (120, 200, 800, 560), "invitado": (1000, 200, 800, 560)},
         "solo": {"x": (386, 200, 1148, 590)}}


def brillos(video, x, y, w, h):
    out = subprocess.run(["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-threads", "2", "-i", str(video), "-vf",
                          f"crop={w}:{h}:{x}:{y},scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
                          "-f", "null", "-"], capture_output=True, text=True).stdout
    return [float(l.split("=")[1]) for l in out.splitlines() if "YAVG=" in l]


def main(T, video):
    d = json.load(open(Path(T) / "proyecto/src/datos.json"))
    fps, malos = d["fps"], []
    cache = {}
    for q in d["planos"]:
        if q["tipo"] not in ZONAS:
            continue
        a, b = round(q["t0"] * fps) + 2, round(q["t1"] * fps) - 2        # 2 cuadros de margen en cada corte
        if q.get("entra"):
            a += round(0.7 * fps)                                          # la entrada a la llamada sube la opacidad
        for quien, z in ZONAS[q["tipo"]].items():
            if z not in cache:
                cache[z] = brillos(video, *z)
            y = cache[z]
            for i in range(max(a, 1), min(b, len(y))):
                if abs(y[i] - y[i - 1]) > SALTO:
                    nombre = q.get("quien", "") if quien == "x" else quien
                    malos.append(f"{i / fps:6.2f} s  {q['tipo']} {nombre}: brillo {y[i - 1]:.0f} -> {y[i]:.0f}")
    if malos:
        print("❌ tarjetas: algo ajeno dentro de la tarjeta (mirar ese segundo):")
        print("\n".join("   " + m for m in malos[:20]))
        return 1
    print("✅ tarjetas: solo cámara dentro de las tarjetas (sin saltos de brillo dentro de doble ni solo)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
