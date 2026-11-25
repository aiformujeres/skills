"""Whisper large-v3 MLX de un wav entero, con palabras: [{w, s, e, p}] (s/e en s, p = probabilidad).
~/.local/share/whisper-venv/bin/python wh.py <voz.wav> <salida.json>   (lo llama oido.py)
10/10/26: sigue LOCAL a propósito (oido.py usa la duración de cada palabra para los arrastres; Groq pega las palabras),
pero por el módulo común: candado de la Mac (2 Whisper a la vez como mucho) y caché por huella del audio."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
import transcripcion_comun as TC
wav, out = sys.argv[1], sys.argv[2]
r = TC.transcribir(wav, modelo="whisper-large-v3", idioma="es", motor="local", temperatura_local=0.0)
ws=[{'w':w['word'],'s':round(w['start'],3),'e':round(w['end'],3),'p':round(w.get('probability',0),3)} for w in r['words']]
json.dump(ws, open(out,'w'), ensure_ascii=False)
print(len(ws))
