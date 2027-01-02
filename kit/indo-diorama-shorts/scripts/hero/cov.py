"""readability test: how much of each phrase the object hides. PASS: under 12 % once the phrase has settled."""
import sys, cv2, numpy as np, kinetic as K
def check(SC, cam, mask, fps=24):
    for k, sc in enumerate(SC):
        w = 0; t = (sc["at"][-1] + .45) if sc.get("at") else sc["t0"]
        while t < min(sc["t1"] - .42, sc["t0"] + 4):
            m = mask(int(t * fps))
            if m is None: break
            A = cv2.warpPerspective(K.layer(sc, t), K.plane(sc, t, cam), (K.W, K.H)); w = max(w, float((A * m).sum() / A.sum())); t += .1
        print("phrase", k, " ".join(l[0] for l in sc["lines"]), "hidden at most %.0f%%" % (100 * w), "PASS" if w < .12 else "MOVE IT")
