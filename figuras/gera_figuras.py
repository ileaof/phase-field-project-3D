# -*- coding: utf-8 -*-
"""Gera as figuras da tese (pt) e dos artigos (en) com os scripts originais, sem altera-los.

Uso:
  Windows: python figuras\\gera_figuras.py win [grupo ...]
  WSL:     python3 /mnt/c/.../phasefield/figuras/gera_figuras.py wsl [grupo ...]
Cada ambiente roda so as figuras dele (os dados 3D em cache .npz estao no Windows; as saidas dos runs, no WSL).
Saidas: pf_resultados\\figuras_tese\\<grupo>\\ (pt) e pf_resultados\\figuras_artigos\\<grupo>\\ (en).
Com IDIOMA_LOG=<arquivo>, registra os textos de cada figura (ver idioma.py).
"""
import os, sys, glob, json, runpy, traceback, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import idioma
import matplotlib
import matplotlib.pyplot as plt

AMB = sys.argv[1] if len(sys.argv) > 1 else ("win" if os.name == "nt" else "wsl")
SO_GRUPOS = set(sys.argv[2:])

if os.name == "nt":
    P = {"REPO": r"C:\Users\ileao\OneDrive\Documentos\phasefield", "RES": r"C:\Users\ileao\pf_resultados",
         "HOME": r"\\wsl.localhost\Ubuntu\home\ileaohpc"}
else:
    P = {"REPO": "/mnt/c/Users/ileao/OneDrive/Documentos/phasefield", "RES": "/mnt/c/Users/ileao/pf_resultados",
         "HOME": os.path.expanduser("~")}

# (ambiente, grupo, script, argumentos, pasta de trabalho)
JOBS = [
    # --- binaria Al-Cu: artigo 2D x 3D (dados em cache no Windows)
    ("win", "01_binario_2d3d", "{RES}/artigo2d3d/fig_stencil.py", [], "{RES}/artigo2d3d"),
    ("win", "01_binario_2d3d", "{RES}/artigo2d3d/fig_morph.py", [], "{RES}/artigo2d3d"),
    ("win", "01_binario_2d3d", "{RES}/artigo2d3d/fig_tips.py", [], "{RES}/artigo2d3d"),
    ("win", "01_binario_2d3d", "{RES}/artigo2d3d/fig_perf.py", [], "{RES}/artigo2d3d"),
    # --- CALPHAD: k(T) da Al-4,5Cu
    ("win", "02_calphad", "{RES}/scheil/plot_kT.py", [], "{RES}/scheil"),
    # --- ternaria Al-3Cu-5Nb, caso A (sem gradiente)
    ("win", "03_ternario_casoA", "{REPO}/ternario/fig_paper_ternario.py", ["cu", "fig2_ternario_inicio.png", "7.5", "15", "30"], "{REPO}/ternario"),
    ("win", "03_ternario_casoA", "{REPO}/ternario/fig_paper_ternario.py", ["cu", "fig3_ternario_tarde.png", "45", "52.5", "60"], "{REPO}/ternario"),
    ("win", "03_ternario_casoA", "{REPO}/ternario/fig_artigo_ternario.py", [], "{REPO}/ternario"),
    ("win", "03_ternario_casoA", "{REPO}/ternario/fig_paper_ternario_alto.py",
     ["cu", "fig_ternario_colunar_Cu.png", "142.5:145", "150:152.5", "157.5:160", "165:167.5"], "{REPO}/ternario"),
    ("win", "03_ternario_casoA", "{REPO}/ternario/fig_paper_ternario_alto.py",
     ["nb", "fig_ternario_colunar_Nb.png", "142.5:145", "150:152.5", "157.5:160", "165:167.5"], "{REPO}/ternario"),
    ("win", "03_ternario_casoA", "{REPO}/ternario/fig_crescimento_longo.py", [], "{REPO}/ternario"),
    # --- ternaria, caso B (direcional): cadeias 2D x 3D
    ("win", "04_ternario_casoB", "{REPO}/ternario/fig_casoB.py", [], "{REPO}/ternario"),
    ("wsl", "04_ternario_casoB", "{REPO}/ternario/compara_cadeia.py",
     ["{HOME}/pf_t2d/t2d_dir", "{HOME}/pf_ter/dir_3d", "{RES}/ternario/compara_cadeia.png", "0.35", "0.65", "0.95"], "{HOME}"),
    ("wsl", "04_ternario_casoB", "{REPO}/ternario/ponta_isoterma.py",
     ["{RES}/ternario/ponta_isoterma_topo.png", "{HOME}/pf_t2d/t2d_dir"], "{HOME}"),   # so le cadeias 2D
    ("wsl", "04_ternario_casoB", "{REPO}/ternario/fig_slab.py",
     ["{HOME}/pf_ter/dir_slab_per_c8", "{RES}/ternario/slab_per_c8.png"], "{HOME}"),
    # --- balanco de energia
    # fig_tau le base/tau*: ~/pf_en/tau2d_fig tem so links para as pastas dos runs (em ~/pf_en/tau2d ha tambem .out)
    ("wsl", "05_energia", "{REPO}/energia/fig_tau.py", ["{HOME}/pf_en/tau2d_fig", "{RES}/energia/demo_tau.png"], "{HOME}"),
    ("win", "05_energia", "{REPO}/energia/fig_d2.py", ["{RES}/energia", "{RES}/energia/d2_en_sem.png"], "{RES}/energia"),
    ("wsl", "05_energia", "{REPO}/energia/fig_comp.py", ["{HOME}/pf_en/comp", "{RES}/energia/comp_final.png"], "{HOME}"),
    # o matplotlib do WSL nao tem a projecao 3d: roda no Windows lendo pelo \\wsl.localhost
    ("win", "05_energia", "{REPO}/energia/fig_3d.py", ["{HOME}/pf_en/comp/3d_en/output/*0.07[45]*.dat", "{RES}/energia/3d_en_75ms.png"], "{RES}/energia"),
    # --- 2D binario: auditoria, aceleracao, fisica corrigida, GPU
    ("wsl", "06_binario_2d", "{REPO}/casos2D/escoamento_bin/bench/fig_valida.py",
     ["{HOME}/pf_esc_bin/val_ref", "{HOME}/pf_esc_bin/val_par", "valida_15ms"], "{HOME}/pf_esc_bin"),
    ("wsl", "06_binario_2d", "{REPO}/casos2D/escoamento_bin/bench/fig_fis.py",
     ["{HOME}/pf_esc_bin/fis3", "fis3", "1200", "800", "917.76"], "{HOME}/pf_esc_bin"),
    ("wsl", "06_binario_2d", "{REPO}/casos2D/escoamento_bin/bench/fig_fis.py",
     ["{HOME}/pf_esc_bin/fis4", "fis4", "1200", "800", "917.76"], "{HOME}/pf_esc_bin"),
    ("wsl", "06_binario_2d", "{REPO}/casos2D/escoamento_bin/bench/compara_fis_gpu.py",
     ["valida_gpu_fis3.png", "fis3", "fis3_gpu", "fis3_gpu32"], "{HOME}/pf_esc_bin"),
    # --- escoamento e graos livres
    ("wsl", "07_escoamento", "{REPO}/casos2D/escoamento_bin/bench/fig_esc.py", ["esc_h100.png", "fis3", "esc_h100"], "{HOME}/pf_esc_bin"),
    ("wsl", "07_escoamento", "{REPO}/casos2D/escoamento_bin/bench/fig_flu.py", ["flu_a.png", "flu_a"], "{HOME}/pf_esc_bin"),
    ("wsl", "07_escoamento", "{REPO}/casos2D/escoamento_bin/bench/fig_flu.py",
     ["flu_refin.png", "flu_refin", "10", "50", "100", "200"], "{HOME}/pf_esc_bin"),
]


# Figuras sem script reprodutivel (renders do Tecplot, montagens antigas) que ja existem nos dois idiomas:
# (grupo, arquivo pt, arquivo en, nome de destino). Copiadas como estao (rodar com o ambiente "win").
COPIAS = [
    ("00_historico", "{RES}/documentos/fig_en/run6_phase_series.png", "{RES}/documentos/fig_en/run6_phase_series.png", "run6_fase_serie.png"),
    ("00_historico", "{RES}/documentos/fig_en/run6_Cu_series.png", "{RES}/documentos/fig_en/run6_Cu_series.png", "run6_Cu_serie.png"),
    ("00_historico", "{RES}/karma/karma_0045000_3d.png", "{RES}/karma/karma_0045000_3d.png", "karma3d_dendrita.png"),
    ("02_calphad", "{RES}/eutetico/fig/E6_fases.png", "{RES}/documentos/fig_en/E6_phases_en.png", "eutetico_E6_fases.png"),
]


def sub(s):
    for k, v in P.items():
        s = s.replace("{" + k + "}", v)
    if os.name == "nt":
        s = s.replace("/", "\\") if (s.startswith("C:") or s.startswith("\\\\")) else s
    return s


def expande(a):
    a = sub(a)
    if "*" in a or "?" in a or "[" in a:
        g = sorted(glob.glob(a))
        if not g:
            raise FileNotFoundError(a)
        return g[-1]
    return a


def main():
    out_pt = os.path.join(P["RES"], "figuras_tese")
    out_en = os.path.join(P["RES"], "figuras_artigos")
    idioma.instala(out_pt, out_en, os.environ.get("IDIOMA_LOG"))
    rc0 = dict(matplotlib.rcParams)
    rel = []
    for amb, grp, scr, args, cwd in JOBS:
        if amb != AMB or (SO_GRUPOS and grp not in SO_GRUPOS):
            continue
        scr = sub(scr); cwd = sub(cwd)
        t0 = time.time(); n0 = len(idioma.gravados())
        try:
            argv = [scr] + [expande(a) for a in args]
            idioma.grupo(grp)
            matplotlib.rcParams.update(rc0)
            os.chdir(cwd)
            sys.path.insert(0, os.path.dirname(scr))
            sys.argv = argv
            runpy.run_path(scr, run_name="__main__")
            st = "ok"
        except SystemExit:
            st = "ok"
        except Exception:
            st = "ERRO: " + traceback.format_exc(limit=3).strip().splitlines()[-1]
        finally:
            plt.close("all")
            if sys.path and sys.path[0] == os.path.dirname(scr):
                sys.path.pop(0)
        novos = [os.path.basename(f) for f in idioma.gravados()[n0:]][::2]
        rel.append({"grupo": grp, "script": os.path.basename(scr), "args": args, "status": st,
                    "figuras": novos, "s": round(time.time() - t0, 1)})
        print(f"[{st[:60]}] {grp} {os.path.basename(scr)} -> {novos} ({rel[-1]['s']} s)", flush=True)
    if AMB == "win":
        import shutil
        for grp, fpt, fen, nome in COPIAS:
            if SO_GRUPOS and grp not in SO_GRUPOS:
                continue
            for src, root in ((fpt, out_pt), (fen, out_en)):
                os.makedirs(os.path.join(root, grp), exist_ok=True)
                shutil.copy2(sub(src), os.path.join(root, grp, nome))
            rel.append({"grupo": grp, "script": "(copia)", "args": [fpt, fen], "status": "ok", "figuras": [nome], "s": 0})
            print(f"[ok] {grp} copia -> {nome}")
    with open(os.path.join(P["RES"], f"figuras_tese_relatorio_{AMB}.json"), "w", encoding="utf-8") as fh:
        json.dump(rel, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
