#!/usr/bin/env python3
"""Paso 5: la cara por cuadro de tmp/cortado.mp4 (Vision). Extrae 1 de cada <cada> cuadros a 640x360 en
tmp/cuadros_cara/ y deja tmp/caras.json {"cada", "ancho", "cajas": {"<cuadro de salida>": [x, y, w, h]}} (px de 640).
Sin caras detectadas, armar.py usa el centro.
uso: python caras.py <T> [cada=2]"""
import json, shutil, subprocess, sys
from pathlib import Path
T = Path(sys.argv[1]); cada = int(sys.argv[2]) if len(sys.argv) > 2 else 2
d = T / "tmp/cuadros_cara"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(T / "tmp/cortado.mp4"), "-vf",
                f"select=not(mod(n\\,{cada})),scale=640:360", "-fps_mode", "passthrough", "-q:v", "4", "-start_number", "0",
                str(d / "%06d.jpg")], check=True)
crudo = T / "tmp/caras_crudo.json"
subprocess.run(["swift", str(Path(__file__).parent / "caras.swift"), str(d), str(crudo)], check=True)
cajas = {str(int(k) * cada): v for k, v in json.load(open(crudo)).items()}
json.dump({"cada": cada, "ancho": 640, "cajas": cajas}, open(T / "tmp/caras.json", "w"))
n = len(list(d.glob("*.jpg")))
print(f"caras en {len(cajas)} de {n} cuadros" + ("" if len(cajas) > 0.5 * n else "  AVISO: pocas caras (armar.py rellena con el centro)"))
