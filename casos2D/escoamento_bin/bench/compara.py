# compara duas saidas Tecplot do 2D (X Y phi T c): diferenca maxima e altura media da frente
import sys, glob, re, numpy as np
def le(d):
    f = (glob.glob(d + "/.*saida_*.dat") + glob.glob(d + "/output/*saida_*.dat"))[0]
    with open(f) as fh:
        linhas = fh.read().splitlines()[4:]
    txt = re.sub(r"(\d)([+-]\d{3})", r"\1E\2", " ".join(linhas))   # e14.7 omite o E com expoente de 3 digitos
    a = np.array(txt.split(), dtype=float).reshape(-1, 5)
    return a[:, 2], a[:, 4]
p1, c1 = le(sys.argv[1]); p2, c2 = le(sys.argv[2])
nx = 1200; ny = p1.size // nx
P1, P2 = p1.reshape(ny, nx), p2.reshape(ny, nx)
fr = lambda P: (P > 0.5).sum(0).mean() * 0.15
print(f"max|dphi| = {abs(p1-p2).max():.3e}   max|dc| = {abs(c1-c2).max():.3e}   frente media {fr(P1):.4f} x {fr(P2):.4f} um")
