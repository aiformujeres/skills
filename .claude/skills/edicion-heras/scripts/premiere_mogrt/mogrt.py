"""Arma un .mogrt de titulo nativo de Premiere con el texto, la fuente, el tamano y la posicion ya puestos.

Premiere 2026 no deja escribir el texto de un grafico por ExtendScript (lo deja en blanco), asi que el texto
va adentro de la plantilla: se parte del "Basic Title.mogrt" de Premiere y se reescribe el bloque binario
"Source Text" (8 bytes de largo + JSON en UTF-16LE). En Premiere queda como un grafico comun: se edita con
la herramienta de texto o desde Graficos esenciales.
"""
import base64, gzip, io, json, re, struct, uuid, zipfile

BASE = "/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app/Contents/Essential Graphics/Basic Title.mogrt"
W, H = 1080, 1920


def _hash(n):
    u = uuid.uuid4().hex
    return f"{u[:8]}-{u[8:12]}-{u[12:16]}-{u[16:20]}-{u[20:24]}{n + 12:08x}"


def _blob(texto, fuente, tam, color, tracking, alineacion, brillo=None, sombra_oscura=None, interlineado=0):
    rgb = (color[0] << 16) | (color[1] << 8) | color[2]
    sombra = {"mShadowAngle": 135, "mShadowBlur": 0, "mShadowColor": 0, "mShadowOffset": 10, "mShadowOpacity": 100,
              "mShadowSize": 0, "mShadowVisible": False}
    if brillo:
        sombra.update({"mShadowBlur": brillo[1], "mShadowColor": rgb, "mShadowOffset": 0,
                       "mShadowOpacity": brillo[0], "mShadowVisible": True})
    elif sombra_oscura:
        sombra.update({"mShadowBlur": sombra_oscura[1], "mShadowColor": 0, "mShadowOffset": 3, "mShadowAngle": 90,
                       "mShadowOpacity": sombra_oscura[0], "mShadowVisible": True})
    p = lambda v: {"mParamValues": [[0, v]]}
    doc = {"mTextParam": {
        "mAlignment": alineacion, "mDefaultRun": [], "mHeight": 0, "mHindiDigits": False, "mIndic": False,
        "mIsVerticalText": False, "mLeading": interlineado, "mLigatures": False, "mRTL": False,
        **sombra,
        "mStyleSheet": {
            "mBaselineOption": p(0), "mBaselineShift": p(0), "mCapsOption": p(0), "mFauxBold": p(False),
            "mFauxItalic": p(False), "mFillColor": p(rgb), "mFillOverStroke": p(True), "mFillVisible": p(True),
            "mFontName": p(fuente), "mFontSize": p(tam), "mKerning": p(0), "mStrokeColor": p(rgb),
            "mStrokeVisible": p(False), "mStrokeWidth": p(1), "mText": texto, "mTracking": p(tracking),
            "mTsumi": p(0)},
        "mTabWidth": 400, "mWidth": 0}, "mVersion": 1}
    s = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-16-le")
    return struct.pack("<Q", len(s)) + s


def hacer(salida, texto, fuente, tam, color=(255, 255, 255), tracking=0, alineacion=2, brillo=None, nombre=None,
          sombra_oscura=None, interlineado=0, liviano=False):
    """La plantilla queda en el cuadro 1920x1080 del Basic Title: cambiarle el cuadro hace que Premiere no la
    dibuje. Al ponerla en la secuencia vertical Premiere le baja la escala del texto a 56,25; la escala (100) y la
    posicion (linea de base, centro horizontal) se ajustan despues por script con colocar_jsx().
    brillo = (opacidad, desenfoque) de un resplandor del color del texto hecho con la sombra del texto;
    sombra_oscura = (opacidad, desenfoque) de una sombra negra corta. Renglones separados con \\r."""
    src = zipfile.ZipFile(BASE)
    defi = json.loads(src.read("definition.json"))
    nombre = nombre or texto[:40]
    defi["capsuleID"] = str(uuid.uuid4())
    defi["capsuleName"] = nombre
    for e in defi["capsuleNameLocalized"]["strDB"]:
        e["str"] = nombre
    for e in defi["clientControls"][0]["value"]["strDB"]:
        e["str"] = texto

    pg = zipfile.ZipFile(io.BytesIO(src.read("project.prgraphic")))
    (interno,) = pg.namelist()
    xml = gzip.decompress(pg.read(interno)).decode("utf-8")
    blob = _blob(texto, fuente, tam, color, tracking, alineacion, brillo, sombra_oscura, interlineado)
    xml, n = re.subn(
        r'(<Name>Source Text</Name>.*?<StartKeyframeValue Encoding="base64" BinaryHash=")[^"]*(">)[^<]*(</StartKeyframeValue>)',
        lambda m: m.group(1) + _hash(len(blob)) + m.group(2) + base64.b64encode(blob).decode() + "\n\t\t" + m.group(3),
        xml, count=1, flags=re.S)
    assert n == 1
    xml = xml.replace("<InstanceName>Your Title Here</InstanceName>", f"<InstanceName>{nombre}</InstanceName>")

    b_pg = io.BytesIO()
    with zipfile.ZipFile(b_pg, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(interno, gzip.compress(xml.encode("utf-8")))
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for n in src.namelist():
            if liviano and n not in ("definition.json", "project.prgraphic", "thumb.png"):
                continue   # sin miniaturas en video ni versiones por idioma: 20 KB en vez de 390 KB
            if n == "definition.json":
                z.writestr(n, json.dumps(defi, ensure_ascii=False))
            elif n == "project.prgraphic":
                z.writestr(n, b_pg.getvalue())
            else:
                z.writestr(n, src.read(n))
    return salida


def colocar_jsx(pista, t_ini, t_fin, x, y, entrada=0.2):
    """ExtendScript que busca el grafico que empieza en t_ini en la pista (0 = V1), lo corta en t_fin, le pone
    escala 100 y la posicion (x = centro, y = linea de base, en pixeles de 1080x1920) y una entrada suave de opacidad."""
    return f"""(function(){{
var s=app.project.activeSequence, t=s.videoTracks[{pista}], c=null;
for(var i=0;i<t.clips.numItems;i++){{ if(Math.abs(t.clips[i].start.seconds-{t_ini})<0.02) c=t.clips[i]; }}
if(!c) return 'no encontrado';
var fin=new Time(); fin.seconds={t_fin}; c.end=fin;
var P=c.components[3].properties; P[3].setValue(100,1); P[2].setValue([{x / W:.6f},{y / H:.6f}],1);
var op=c.components[0].properties[0]; op.setTimeVarying(true);
var a=new Time(); a.seconds=c.inPoint.seconds; var b=new Time(); b.seconds=c.inPoint.seconds+{entrada};
op.addKey(a); op.setValueAtKey(a,0,1); op.addKey(b); op.setValueAtKey(b,100,1);
return c.name+' '+c.start.seconds.toFixed(3)+'-'+c.end.seconds.toFixed(3);
}})()"""
