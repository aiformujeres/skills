# Como control/fluidez/escala48.py, pero ORB solo sobre la pared: dos franjas a los costados (x < 230 y x > 850,
# y 150-1000), fuera de Persona, del subtítulo (fijo en pantalla: con el cuadro entero RANSAC se traba en él y da 0 %)
# y del logo de arriba. Uso: escala48_pared.py video.mp4 c0 c1 [c_offset]
import cv2, numpy as np, sys
v, c0, c1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); off = int(sys.argv[4]) if len(sys.argv) > 4 else 0
cap = cv2.VideoCapture(v); cap.set(cv2.CAP_PROP_POS_FRAMES, c0 - off)
CL = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8)); orb = cv2.ORB_create(nfeatures=4000, fastThreshold=3, edgeThreshold=15)
prev = None
print("c48 f24 escala% dx dy puntos")
for c in range(c0, c1 + 1):
    ok, im = cap.read()
    if not ok: break
    g = CL.apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
    m = np.zeros(g.shape, np.uint8); m[150:1000, 0:230] = 255; m[150:1000, 850:1080] = 255
    k, d = orb.detectAndCompute(g, m)
    if prev is not None and d is not None and prev[2] is not None:
        pk, pd = prev[1], prev[2]
        mm = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(pd, d, k=2)
        bue = [x[0] for x in mm if len(x) == 2 and x[0].distance < 0.8 * x[1].distance]
        pa = np.float32([pk[x.queryIdx].pt for x in bue]); pb = np.float32([k[x.trainIdx].pt for x in bue])
        M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=1.5, maxIters=5000) if len(bue) >= 6 else (None, None)
        if M is None: print(c, c / 2 - 0.25, "sin_puntos", len(bue))
        else: print(c, c / 2 - 0.25, "%+.2f" % ((np.hypot(M[0, 0], M[1, 0]) - 1) * 100), "%+.1f %+.1f" % (M[0, 2], M[1, 2]), int(inl.sum()))
    prev = (g, k, d)
