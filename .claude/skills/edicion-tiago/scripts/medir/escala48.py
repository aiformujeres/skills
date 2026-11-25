# Escala y corrimiento entre cuadros consecutivos de un video a 48 cps (ORB + CLAHE + estimateAffinePartial2D RANSAC,
# cuadro entero), más la diferencia media en una franja de pared. Uso: escala48.py video.mp4 c0 c1 [c_offset]
# c_offset = número de cuadro a 48 del primer cuadro del video (para renders con --frames).
import cv2, numpy as np, sys
v, c0, c1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); off = int(sys.argv[4]) if len(sys.argv) > 4 else 0
cap = cv2.VideoCapture(v); cap.set(cv2.CAP_PROP_POS_FRAMES, c0 - off)
CL = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8)); orb = cv2.ORB_create(nfeatures=6000, fastThreshold=3, edgeThreshold=15)
prev = None
print("c48 f24 escala% dx dy puntos dif_pared")
for c in range(c0, c1 + 1):
    ok, im = cap.read()
    if not ok: break
    g = CL.apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); k, d = orb.detectAndCompute(g, None)
    if prev is not None:
        pg, pk, pd, pim = prev
        mm = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(pd, d, k=2)
        bue = [m[0] for m in mm if len(m) == 2 and m[0].distance < 0.8 * m[1].distance]
        pa = np.float32([pk[m.queryIdx].pt for m in bue]); pb = np.float32([k[m.trainIdx].pt for m in bue])
        M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=1.5, maxIters=5000)
        # franja de pared: arriba a la izquierda y a la derecha (y 250-650), fuera de Persona
        z = np.concatenate([np.abs(im[250:650, 0:200].astype(int) - pim[250:650, 0:200].astype(int)).ravel(), np.abs(im[250:650, 880:1080].astype(int) - pim[250:650, 880:1080].astype(int)).ravel()]).mean()
        print(c, c / 2 - 0.25, "%+.2f" % ((np.hypot(M[0, 0], M[1, 0]) - 1) * 100), "%+.1f %+.1f" % (M[0, 2], M[1, 2]), int(inl.sum()), "%.2f" % z)
    prev = (g, k, d, im)
