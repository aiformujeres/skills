"""Uso: python3 agregar.py < filas.jsonl  (upsert por id en inventario.json y rehace INVENTARIO.md)"""
import json,sys,os
P=os.path.expanduser('~/.claude/skills/analizar-edicion/piezas')
S=os.path.dirname(os.path.abspath(__file__))  # textos del md al lado de este script
J=f'{P}/inventario.json'
filas=json.load(open(J))
idx={f['id']:i for i,f in enumerate(filas)}
for l in sys.stdin:
    l=l.strip()
    if not l or l.startswith('//'): continue
    f=json.loads(l)
    if f['id'] in idx: filas[idx[f['id']]].update(f)
    else: idx[f['id']]=len(filas); filas.append(f)
json.dump(filas,open(J,'w'),ensure_ascii=False,indent=1)
PARTES=[("corte-voz","Corte y voz"),("subtitulos","Subtítulos"),("texto-gigante","Texto gigante y detrás de la cabeza"),
("recorte-persona","Recorte de persona y máscaras"),("tarjetas-3d","Tarjetas, paneles y 3D"),("camara","Cámara (empuje, deriva, sacudón, encuadre)"),
("transiciones","Transiciones"),("broll-imagenes","B-roll e imágenes"),("color-look","Color y look"),("musica-mezcla","Música y mezcla"),
("sfx","Efectos de sonido"),("exportar-premiere","Exportar y Premiere"),("control-calidad","Control de calidad"),("base-flujo","Base de proyecto, plan y fuentes")]
EST={"aprobada":"Aprobada","usada":"Usada sin veredicto","descartada":"Descartada","rechazada":"Rechazada"}
def esc(s): return str(s or '').replace('|','\\|').replace('\n',' ')
out=[]
for k,t in PARTES:
    fs=[f for f in filas if f['parte']==k]
    if not fs: continue
    out.append(f"### {t} ({len(fs)})\n")
    out.append("| id | Pieza | Ruta (archivo :: componente o función) | Qué hace | Estado y veredicto | Reuso | Duplicados / mejor versión |")
    out.append("|---|---|---|---|---|---|---|")
    orden={"aprobada":0,"usada":1,"rechazada":2,"descartada":3}
    for f in sorted(fs,key=lambda f:(orden.get(f['estado'],9),f['id'])):
        ruta=esc(f['ruta'])+(f" :: `{esc(f['componente'])}`" if f.get('componente') else '')
        ver=EST.get(f['estado'],f['estado'])+(f": {esc(f.get('veredicto'))}" if f.get('veredicto') else '')
        reu=esc(f['reuso'])+(f": {esc(f.get('reuso_detalle'))}" if f.get('reuso_detalle') else '')
        out.append(f"| {f['id']} | {esc(f['nombre'])} | `{ruta}` | {esc(f['que_hace'])} | {ver} | {reu} | {esc(f.get('duplicados'))} |")
    out.append("")
def txt(n):
    p=f'{S}/{n}'
    return open(p).read().strip() if os.path.exists(p) else '(pendiente)'
n=len(filas); na=sum(f['estado']=='aprobada' for f in filas)
md=f"""# Inventario de piezas reutilizables de edición

Fecha: 2026-10-19. {n} piezas, {na} aprobadas por Leandro. Filas filtrables en `inventario.json` (mismos campos).
Rutas: `~/.claude/skills/` se abrevia `skills/`; `~/Claude-bases/` se abrevia `bases/`.

## Base común (arranca puesta en cada estilo nuevo)

{txt('base_comun.md')}

## Resumen

{txt('resumen.md')}

## Cómo arrancaría el próximo estilo

{txt('arranque.md')}

## Leyenda

- **Estado:** Aprobada (con la frase de Leandro y el estilo), Usada sin veredicto, Rechazada (la versión de ese estilo no le
  gustó, la pieza puede servir), Descartada (no volver a usar, con el porqué).
- **Reuso:** "tal cual", "con parámetros" (cuáles) o "atada" (a qué y por qué).
- Campos del json: id, parte, nombre, ruta, componente, que_hace, estado, veredicto, estilo, reuso, reuso_detalle, duplicados.

## Tablas por parte de la edición

""" + "\n".join(out)
open(f'{P}/INVENTARIO.md','w').write(md)
print(n,'filas,',na,'aprobadas')
