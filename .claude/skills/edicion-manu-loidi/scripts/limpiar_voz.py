# Voz de la v3: la de la charla (cortada por el motor Heras, sin procesar) con la cadena suave de la v6b.
# uso: python3 scripts/limpiar_voz.py  -> trabajo/voz_limpia.wav (mismos tiempos que trabajo/heras/tmp/voz_cruda.wav)
import subprocess
CADENA = ("highpass=f=80:poles=2,"                                   # solo el retumbe de abajo de la voz
          "equalizer=f=220:t=q:w=1.2:g=-3,"                          # un poco menos de caja
          "equalizer=f=2800:t=q:w=1.5:g=2,"                          # un poco de presencia
          "acompressor=threshold=-24dB:ratio=2:attack=10:release=150:makeup=2")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'trabajo/heras/tmp/voz_cruda.wav', '-af', CADENA, '-ar', '48000', '-ac', '1',
                'trabajo/voz_limpia.wav'], check=True)
