# Palabras del crudo pasadas al tiempo del video cortado (tmp/piezas.json: [t_video, ini_crudo, fin_crudo]).
# Sale trabajo/palabras_video.json [{w, a, b, crudo}] y lo imprime con el tiempo de video.
import json
H = 'trabajo/heras'
P = json.load(open(f'{H}/tmp/piezas.json'))
W = json.load(open(f'{H}/palabras/crudo.json'))['words']
out = []
for t, a, b in P:
    for w in W:
        m = (w['start'] + w['end']) / 2
        if a - 0.02 <= m <= b:
            out.append({'w': w['word'].strip(), 'a': round(t + max(w['start'], a) - a, 3), 'b': round(t + min(w['end'], b) - a, 3),
                        'crudo': w['start']})
json.dump(out, open('trabajo/palabras_video.json', 'w'), ensure_ascii=False, indent=0)
print(' '.join(f"{x['w']}[{x['a']:.2f}]" for x in out))
