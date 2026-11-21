# -*- coding: utf-8 -*-
"""Ladrilha uma saida 3D (paredes espelhadas) em n x n por espelhamento, gerando um estado
periodico em x e y para continuar com o contorno periodico (linha 46 = 1 1).
Bloco fisico = celulas 2..n-1 (dominio do soluto, fluxo zero nas faces); o ladrilho
[B, B invertido] e periodico com periodo 2(n-2). A malha nova tem 2(n-2)+4 celulas
(interior 3..N-2 + duas fantasmas de cada lado, preenchidas por periodicidade).
Uso: python ladrilha.py <saida.dat> <novo.dat> [n=2]"""
import sys
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
rep = int(sys.argv[3]) if len(sys.argv) > 3 else 2
cab = open(src).readlines()[:4]
h = cab[3]
nx = int(h.split("I=")[1].split(",")[0]); ny = int(h.split("J=")[1].split(",")[0]); nz = int(h.split("K=")[1].split(",")[0])
a = np.loadtxt(src, skiprows=4)
assert a.shape[0] == nx*ny*nz, a.shape
dx = a[1, 0] - a[0, 0]
F = [a[:, c].reshape(nz, ny, nx) for c in (3, 4, 5, 6)]   # phi, T, c1, c2 em (z, y, x)

def ladrilha(f):
    b = f[:, 1:ny-1, 1:nx-1]                       # celulas 2..n-1
    bx = np.concatenate([b, b[:, :, ::-1]] * (rep // 2), axis=2)
    bxy = np.concatenate([bx, bx[:, ::-1, :]] * (rep // 2), axis=1)
    return np.pad(bxy, ((0, 0), (2, 2), (2, 2)), mode="wrap")

G = [ladrilha(f) for f in F]
NZ, NY, NX = G[0].shape
k, j, i = np.meshgrid(np.arange(NZ), np.arange(NY), np.arange(NX), indexing="ij")
z0 = a[::nx*ny, 2]
out = np.column_stack([i.ravel()*dx, j.ravel()*dx, z0[k.ravel()]] + [g.ravel() for g in G])
with open(dst, "w", newline="\n") as fo:
    fo.writelines(cab[:3])
    fo.write(f' T=" " ,I={NX:4d},J={NY:4d},K={NZ:4d},F=POINT\n')
    np.savetxt(fo, out, fmt="%16.7E")
print(f"{nx}x{ny}x{nz} -> {NX}x{NY}x{NZ}; periodo {NX-4} x {NY-4} celulas = {(NX-4)*dx*1e6:.2f} um")
# verificacao: interior periodico e media de soluto igual a do bloco original
b = [f[:, 1:ny-1, 1:nx-1] for f in F]
print("medias c1, c2: original %.10f %.10f  ladrilho %.10f %.10f" % (b[2].mean(), b[3].mean(), G[2][:, 2:-2, 2:-2].mean(), G[3][:, 2:-2, 2:-2].mean()))
