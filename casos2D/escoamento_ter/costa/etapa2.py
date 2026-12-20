# -*- coding: utf-8 -*-
r"""ETAPA 2 da reproducao discreta por posicao: elemento de volume da zona pastosa resfriado ate o fim do eutetico.
Recorta uma fatia da ultima saida da etapa 1 (corta_fatia.py) e a resfria com o mesmo G e taxa
R2 = (T_L - T_S)/t_SL, de modo que o tempo local de solidificacao seja o do experimento. A malha engrossa em
trechos (fator 1,5, ja no primeiro corte) a medida que o lambda2 esperado cresce (NCEL celulas por lambda2, padrao 20, lei experimental
lambda2 = A t^b), para que o custo nao exploda nas posicoes lentas. Cada trecho e um reinicio (restart.dat).
Uso (no WSL): python3 etapa2.py <caso> <G> <R2> <T_fim> <A> <b> <ext_baixo_um> <ext_cima_um> [dx_max_um]
  -> ~/pf_costa/<caso>/e2_<k>; historico em ~/pf_costa/<caso>/e2.log"""
import sys, os, glob, subprocess, re, shutil
B = "/mnt/c/Users/ileao/OneDrive/Documentos/phasefield"
C = B + "/casos2D/escoamento_ter"
caso, G, R2, Tfim, A, b, eb, ec = sys.argv[1], *map(float, sys.argv[2:9])
dxmax = float(sys.argv[9]) if len(sys.argv) > 9 else 1e9
NCEL = float(os.environ.get("NCEL", "20"))
# Ruido da etapa 2 (aprovado pelo usuario 2026-12-17): com dx <= 0,75 um o ruido de 0,05 sorteado a cada passo
# desestabiliza os filmes de liquido ricos em Cu (Cu em xadrez -> NaN a ~853 K no Nb_P30r). Se existir
# ~/pf_costa/ruido_etapa2.txt, a amplitude nele (ex.: 0.0d0) substitui a da etapa 1 em todos os trechos.
_rf = os.path.expanduser("~/pf_costa/ruido_etapa2.txt")
RUIDO = [f"amplitude do ruido={open(_rf).read().split()[0]}"] if os.path.exists(_rf) else []
# Trechos de no maximo TRECHO_MAX s simulados (aprovado pelo usuario 2026-12-18): no Nb_P50r o trecho final de
# 144 s explodiu em NaN a ~831 K (instabilidade de escala de malha que cresce ~20 s apos cada partida), e o mesmo
# campo reiniciado a 833 K passou limpo. Um trecho cortado pelo limite continua com o mesmo dx (sem engrossar).
TMAX = float(os.environ.get("TRECHO_MAX", "10"))
H = os.path.expanduser(f"~/pf_costa/{caso}")
log = open(f"{H}/e2.log", "a")
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()

def ultima(d):
    fs = glob.glob(f"{d}/output/*saida_*.dat") + glob.glob(f"{d}/*saida_*.dat")
    return max(fs, key=lambda f: float(re.search(r"time_\s*([\d.Ee+-]+)s", f).group(1)))

def cab(f):
    L = open(f).readline; _ = L(); _ = L(); _ = L(); l = L()
    return int(l.split("I=")[1].split(",")[0]), int(l.split("J=")[1].split(",")[0])

src = ultima(f"{H}/e1")
t1 = open(f"{H}/e1/caso.txt").read().split()
dx = float([s for s in t1 if s.startswith("dx=")][0][3:])
P("etapa 2", caso, "de", src, "G", G, "R2", R2, "T_fim", Tfim)
# tempo local ja decorrido ~ (T_L - T_ponta)/R2 e desprezado: t comeca em 0 no corte
t, k, a0, a1 = 0.0, 0, f"ponta-{eb:g}", f"ponta+{ec:g}"
cont = False                                          # True: trecho anterior cortado por TMAX -> mesmo dx
while True:
    d = f"{H}/e2_{k}"
    if os.path.isdir(d) and os.path.exists(f"{d}/fim.txt"):          # trecho ja feito: retoma
        w = open(f"{d}/fim.txt").read().split()
        src = ultima(d); t = float(w[0]); dx = float(w[1]); cont = len(w) > 2 and w[2] == "cont"
        a0, a1 = "0", "1e9"; k += 1; continue
    os.makedirs(f"{d}/output", exist_ok=True)
    # cada trecho engrossa dx em 1,5x (inclusive o primeiro); termina quando A t^b >= NCEL*1,5*dx
    dxn = dx if cont else min(dx*1.5, dxmax)
    lam_alvo = NCEL*min(dxn*1.5, dxmax*1.0001)
    t_prox = (lam_alvo/A)**(1/b) if dxn*1.5 <= dxmax + 1e-12 else 1e9
    out = subprocess.run(["python3", f"{C}/bench/corta_fatia.py", src, f"{d}/restart.dat", a0,
                          a1 if a1 != "1e9" else "1e9", f"{dxn}"], capture_output=True, text=True)
    P(out.stdout.strip(), out.stderr.strip()[-300:])
    m = re.search(r"Nx (\d+)\s+Ny (\d+).*T base ([\d.]+)", out.stdout)
    nx, ny, Tb = int(m.group(1)), int(m.group(2)), float(m.group(3))
    Ttopo = Tb + G*ny*dxn*1e-6
    t_end_T = (Ttopo - Tfim)/R2                       # quando todo o elemento passa de T_fim
    dur = max(min(t_prox, t + t_end_T) - t, 0.0)
    cont = dur > TMAX
    dur = min(dur, TMAX)
    fim = (not cont) and (t + dur) >= t + t_end_T - 1e-12
    dts = (dxn*1e-6)**2/(5*3e-9)
    ns = max(int(round(dur/4/dts)), 1)
    for f in ("ternario.dat", "eutetico.dat"): shutil.copy(f"{H}/e1/{f}", f"{d}/{f}")
    dxm = f"{dxn*1e-6:.4e}".replace("e", "d")
    subprocess.run(["python3", f"{B}/ternario/mk_entrada.py", f"{H}/e1/entrada.dat", f"{d}/entrada.dat",
                    f"pontos em x={nx}", f"pontos em y={ny}", f"largura da malha em y={dxm}", f"largura da malha em x={dxm}",
                    f"tempo de parada={dur:.6g}d0", f"Numeros de D_time={ns}", f"temperatura inicial={Tb:.4f}d0",
                    f"taxa de resfriamento={R2:.6g}d0", "reinicio:=1  0"] + RUIDO, check=True)
    P(f"trecho {k}: t {t:.4g}-{t+dur:.4g} s  dx {dxn:.4g} um  {nx}x{ny}  T base {Tb:.3f} topo {Ttopo:.3f} K  "
      f"passos {dur/dts:.3g}")
    r = subprocess.run(f"cd {d} && source {B}/ternario/gpu_env.sh 2>/dev/null; /usr/bin/time -f 'TEMPO %e s' "
                       f"$HOME/pf_eut/pf2dt_gpu > log.txt 2> tempo.txt", shell=True, executable="/bin/bash")
    P(open(f"{d}/tempo.txt").read().strip()[-80:])
    src = ultima(d); t += dur; dx = dxn
    open(f"{d}/fim.txt", "w").write(f"{t} {dx}{' cont' if cont else ''}\n")
    a0, a1 = "0", "1e9"; k += 1
    if fim: break
P("FIM etapa 2", caso, "t", t)
