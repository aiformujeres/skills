# Zoom horneado en los cuadros del crudo (04/10/26). Para cada cuadro f (0-based, archivo f+1 de public/v2/cuadro/),
# la transformación de semejanza que lleva el cuadro f-1 al f (ORB + estimateAffinePartial2D RANSAC), solo sobre el
# cuarto (máscara de base24 invertida y agrandada: Persona y micrófono fuera). escala > 1 = el cuarto se ve más grande en f.
# cx, cy = punto fijo del zoom (en píxeles del cuadro 1080x1620). Salida: zoom_horneado.csv
import cv2, numpy as np, csv, sys, os
from multiprocessing import Pool
B = os.path.dirname(os.path.abspath(__file__)) + "/../../public"
N = 1205
CL = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8))
def gris(i):
    # el cuarto es oscuro y desenfocado: sin CLAHE, ORB pone el 99 % de los puntos sobre Persona
    return CL.apply(cv2.imread(f"{B}/v2/cuadro/{i+1:04d}.jpg", cv2.IMREAD_GRAYSCALE))
def masc(i):
    m = cv2.imread(f"{B}/base24/mascaras/{i+1:04d}.png", cv2.IMREAD_GRAYSCALE)
    m = cv2.dilate((m > 40).astype(np.uint8), np.ones((41, 41), np.uint8))
    return ((1 - m) * 255).astype(np.uint8)
orb = None
def par(f):
    global orb
    if orb is None:
        orb = cv2.ORB_create(nfeatures=5000, fastThreshold=3, edgeThreshold=15)
    a, b = gris(f - 1), gris(f)
    ka, da = orb.detectAndCompute(a, masc(f - 1))
    kb, db = orb.detectAndCompute(b, masc(f))
    if da is None or db is None or len(ka) < 10 or len(kb) < 10:
        return [f, 1, 0, 0, 0, 0, "", ""]
    bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    mm = bf.knnMatch(da, db, k=2)
    bue = [m[0] for m in mm if len(m) == 2 and m[0].distance < 0.8 * m[1].distance]
    if len(bue) < 8:
        return [f, 1, 0, 0, 0, len(bue), "", ""]
    pa = np.float32([ka[m.queryIdx].pt for m in bue]); pb = np.float32([kb[m.trainIdx].pt for m in bue])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=5000, confidence=0.999)
    if M is None:
        return [f, 1, 0, 0, 0, len(bue), "", ""]
    s = float(np.hypot(M[0, 0], M[1, 0])); ang = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    nin = int(inl.sum())
    # punto fijo: (I - A) c = t
    A = M[:, :2]; t = M[:, 2]
    cx = cy = ""
    if abs(s - 1) > 0.003:
        try:
            c = np.linalg.solve(np.eye(2) - A, t); cx, cy = round(float(c[0]), 1), round(float(c[1]), 1)
        except Exception:
            pass
    return [f, round(s, 5), round(float(t[0]), 2), round(float(t[1]), 2), round(ang, 3), nin, cx, cy]
if __name__ == "__main__":
    with Pool(8) as p:
        filas = p.map(par, range(1, N), chunksize=8)
    filas = [[0, 1, 0, 0, 0, "", "", ""]] + filas
    with open(os.path.dirname(os.path.abspath(__file__)) + "/zoom_horneado.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["cuadro", "escala", "dx", "dy", "giro_grados", "puntos_buenos", "centro_x", "centro_y"]); w.writerows(filas)
    print("listo", len(filas))
