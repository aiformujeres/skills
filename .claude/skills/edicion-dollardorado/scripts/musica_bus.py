"""Cama de música de edicion-dollardorado (lo que se usó en la prueba del 06, 25/10/26).
Uso: $P musica_bus.py  (editar PR, tema, desde, cortes). Escribe musica_bus.wav; render.sh la mezcla bajo la voz.
"""
import sys, numpy as np, subprocess, json
sys.path.insert(0, "/Users/lean/Claude-bases/musica-sin-copyright")
import musica as mu
PR="/Users/lean/Claude-bases/2026-10-25 prueba estilo Dollar Dorado - anuncio 06/proyecto"
voz = mu.leer(f"{PR}/voz.wav"); n = len(voz)
mus = mu.leer(mu.ruta("mixkit-chill-bro-494"), desde=14.0, dur=n/mu.SR + 1.0)[:n]
mus = mus * mu.ducking(voz, n)[:, None]
g = mu.nivelar(voz, mus, 13.5); mus = mus * g
SR = mu.SR
env = np.ones(n)
# corte del hook: muda 6,20-7,08 s (remate "déjame hacerlos yo por ti"), fade out 3 cuadros, vuelve seca con el corte
a, b = int(6.20*SR), int(7.08*SR); f = int(0.1*SR)
env[a-f:a] = np.linspace(1, 0, f); env[a:b] = 0
# fade in 12 cuadros al arrancar (cama ya está desde el cuadro 0 en Toni: fade corto)
f0 = int(0.25*SR); env[:f0] = np.minimum(env[:f0], np.linspace(0, 1, f0))
# final: fade out en los últimos 0,4 s
env[-int(0.4*SR):] = np.minimum(env[-int(0.4*SR):], np.linspace(1, 0, int(0.4*SR)))
bus = mus * env[:, None]
raw = bus.astype(np.float32).tobytes()
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-",f"{PR}/musica_bus.wav"], input=raw, check=True)
r = mu.medir(f"{PR}/voz.wav", f"{PR}/musica_bus.wav"); print("ganancia", round(20*np.log10(g),1), "dB |", mu.texto_medida(r))
