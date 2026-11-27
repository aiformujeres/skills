"""Versión Linux de analizar-edicion/kit/recorte_lote (que usa Vision de Apple). Misma interfaz:
recorte_lote <cuadros> <mascaras> [rapido|equilibrado|preciso]
Por cada <n>.jpg deja <mascaras>/<n>.png (gris, blanco = persona) e imprime {"img": "<n>", "cara": [x, y, w, h]}
(fracciones, y desde arriba; [] sin cara). Usa MediaPipe (segmentación selfie multiclase + detector de caras)."""
import json, sys
from pathlib import Path
import cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

M = Path(__file__).resolve().parent / "modelos"
if len(sys.argv) < 3:
    print("uso: recorte_lote <cuadros> <mascaras> [calidad]"); sys.exit(1)
ent, sal = Path(sys.argv[1]), Path(sys.argv[2]); sal.mkdir(parents=True, exist_ok=True)
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=str(M / "selfie_multiclass_256x256.tflite")), output_confidence_masks=True))
cara = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(
    base_options=BaseOptions(model_asset_path=str(M / "blaze_face_short_range.tflite")), min_detection_confidence=0.4))
for f in sorted(ent.glob("*.jpg")):
    bgr = cv2.imread(str(f))
    if bgr is None: continue
    h, w = bgr.shape[:2]
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    r = seg.segment(img)
    fondo = r.confidence_masks[0].numpy_view()            # categoría 0 = fondo; el resto es persona
    m = np.clip(1.0 - fondo, 0, 1)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    cv2.imwrite(str(sal / (f.stem + ".png")), (m * 255).astype(np.uint8))
    c = []
    det = cara.detect(img).detections
    if det:
        b = max(det, key=lambda d: d.bounding_box.width).bounding_box
        c = [b.origin_x / w, b.origin_y / h, b.width / w, b.height / h]
    print(json.dumps({"img": f.stem, "cara": c}), flush=True)
# MediaPipe falla al cerrarse solo al salir de Python: se cierra a mano y se sale sin destructores
import os
seg.close(); cara.close(); sys.stdout.flush(); os._exit(0)
