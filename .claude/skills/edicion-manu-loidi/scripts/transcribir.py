# Transcribe con Groq (caché compartida) los archivos que se le pasen. uso: transcribir.py SALIDA_DIR archivo...
import sys, json, os, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/Claude-bases/kit-cortes'))
import transcripcion_comun as T
out = sys.argv[1]
for f in sys.argv[2:]:
    dst = os.path.join(out, os.path.splitext(os.path.basename(f))[0] + '.json')
    if os.path.exists(dst): print('ya', dst); continue
    wav = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f,'-vn','-ac','1','-ar','16000',wav], check=True)
    r = T.transcribir(wav, idioma='es', motor=os.environ.get('MOTOR','groq'), prompt='Clase de oratoria de Manu Casaubon en la UTN.')
    json.dump(r, open(dst,'w'), ensure_ascii=False)
    os.remove(wav); print(dst, len(r.get('words',[])), r.get('motor'))
