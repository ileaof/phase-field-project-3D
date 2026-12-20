<p align="right">
  <a href="README.md"><img src="https://img.shields.io/badge/Leia%20em-Portugu%C3%AAs-009C3B?style=for-the-badge" alt="Leia em português"></a>
  <img src="https://img.shields.io/badge/Language-English-1F6FEB?style=for-the-badge" alt="English (current)">
</p>

# Phase-Field 3D — Dendritic Solidification of Alloys (Al–Cu)

![Fortran](https://img.shields.io/badge/Fortran-90%2F2003-734f96?logo=fortran&logoColor=white)
![OpenMP](https://img.shields.io/badge/OpenMP-5.x-0088CC)
![CPU](https://img.shields.io/badge/CPU-OpenMP%20threads-blue)
![GPU](https://img.shields.io/badge/GPU-OpenMP%20target%20offload-76B900?logo=nvidia&logoColor=white)

**3D phase-field** simulation of dendritic growth during the solidification of a
binary **Al–Cu** alloy, solving the coupled **phase**, **solute concentration** and
**temperature** fields on a Cartesian finite-difference grid.

The code runs on the **CPU (multithreaded OpenMP)** and, transparently, on the
**GPU (OpenMP *target offloading*)** — the choice is made **at run time**, from a
**single executable**, without changing the numerical algorithm.

<table align="center">
  <tr>
    <td align="center"><img src="docs/run6/fase_75ms.png" alt="3D Al-Cu columnar dendrites at 75 ms, phase field in Tecplot" width="460"></td>
    <td align="center"><img src="docs/run6/caso2D_75ms.png" alt="2D Al-Cu columnar dendrites at 75 ms, Cu concentration" width="400"></td>
  </tr>
  <tr>
    <td align="center"><em>3D, t = 75 ms: red = solid (iso-surface &phi; = 0.5),<br>blue = liquid (walls x = 0 and y = 0). Domain 51×51×105 µm.</em></td>
    <td align="center"><em>2D, t = 75 ms: Cu concentration (mol%).<br>Domain 180×120 µm.</em></td>
  </tr>
</table>

<p align="center">
  <em>Al–Cu columnar dendrites with the same parameters (T0 = 922 K, cooling rate
  19.84 K/s) in 3D and in the original 2D code. Details and a guide to reproduce them in
  <a href="docs/run6/">docs/run6</a>.</em>
</p>

---

## 🎞️ Gallery

### 2D × 3D with the same parameters

<p align="center">
  <img src="docs/galeria/2d3d_Cu_45_75ms.jpg" alt="2D and 3D comparison of Al-Cu dendrites at 45, 60 and 75 ms" width="720">
</p>
<p align="center"><em>Al–Cu at 45, 60 and 75 ms: Cu in 2D (left), slice of the 3D run (centre) and 3D
solid, iso-surface &phi; = 0.5 (right). Figure labels in Portuguese.</em></p>

### Ternary eutectic Al–6Cu–3Si

<table align="center">
  <tr>
    <td align="center"><img src="docs/galeria/eutetico_AlCuSi_anim.gif" alt="Animation of dendritic growth and the eutectic front in Al-6Cu-3Si" width="330"></td>
    <td align="center"><img src="docs/galeria/eutetico_AlCuSi_serie.jpg" alt="Time series from 60 to 115 ms of the Al-6Cu-3Si eutectic" width="560"></td>
  </tr>
  <tr>
    <td colspan="2" align="center"><em>&alpha;-Al dendrites (red) growing into the liquid (blue) and the eutectic
    front (yellow) rising through the mushy zone up to 115 ms; 90 × 135 µm domain, GPU.</em></td>
  </tr>
</table>

### Flow in the liquid (2D Stokes–Brinkman)

<table align="center">
  <tr>
    <td align="center"><img src="docs/galeria/escoamento_AlCu_anim.gif" alt="Animation of an Al-Cu dendrite with and without lid-driven flow" width="460"></td>
  </tr>
  <tr>
    <td align="center"><em>Al–Cu: no flow (top), lid moving at 3 mm/s with streamlines (middle)
    and the Cu difference between the two cases (bottom).</em></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/galeria/escoamento_AlCuNb_anim.gif" alt="Animation of the Al-3Cu-5Nb phase field with no flow, natural convection and a moving lid" width="900"></td>
  </tr>
  <tr>
    <td align="center"><em>Al–3Cu–5Nb (phase field): no flow, natural convection and lid at 3 mm/s.</em></td>
  </tr>
</table>

### Secondary dendrite arm spacing in the ingots

<p align="center">
  <img src="docs/galeria/lingote_Nb_P90_bracos_en.jpg" alt="Evolution of the dendrite arms of Al-3Cu-5Nb-0.1Fe at the 90 mm position" width="900">
</p>
<p align="center"><em>Al–3Cu–5Nb–0.1Fe at 90 mm from the mould: stage 1 (growth under the measured G
and V<sub>L</sub>) and stage 2 (slice cooled until the end of t<sub>SL</sub> = 254 s), in which the arms
coarsen without any imposed coarsening law.</em></p>
<p align="center">
  <img src="docs/galeria/lingote_Nb_lambda2_tSL_en.jpg" alt="Lambda 2 versus local solidification time: phase field, experiment and models" width="560">
</p>
<p align="center"><em>&lambda;<sub>2</sub> × t<sub>SL</sub> at the 8 ingot positions: 2D phase field
(red circles), experiment, and the MRB models with the continuum &Gamma; and with the molecular-dynamics &Gamma;.
Scripts in <a href="casos2D/escoamento_ter/costa/">casos2D/escoamento_ter/costa</a>.</em></p>

---

## ✨ Highlights

- **One code, two paths.** The GPU is detected at run time
  (`omp_get_num_devices()`); if an *offload* device is present, the *kernels*
  run on the GPU; otherwise the existing CPU/OpenMP implementation is used.
- **GPU-resident data.** The seven fields stay in device memory for the whole
  time loop (`target enter/exit data`) — practically no CPU↔GPU transfers
  inside the loop.
- **Numerical equivalence.** The *kernel* bodies are **single-source**
  (`INCLUDE`), so CPU and GPU give the same results up to floating-point
  round-off (verified).
- **Built-in profiling.** At every output a performance summary
  (`omp_get_wtime`) is printed and a cumulative run log is written.
- **Portable.** Works with `nvfortran` (NVIDIA HPC SDK), `ifx` (Intel)
  and standard OpenMP 5.x directives (no proprietary extensions).

---

## 🧭 Solver flow

```mermaid
flowchart TD
    A[entrada: read config, allocate, initialise] --> B[W0_E0: compute W0, E0]
    B --> C{omp_get_num_devices > 0?}
    C -->|yes| D[target enter data<br/>fields resident on GPU]
    C -->|no| E[CPU OpenMP path]
    D --> F[Time loop]
    E --> F
    F --> G[temperatura<br/>heat equation]
    G --> H[equacao_campo_fase<br/>anisotropic phase]
    H --> I[concentracao_soluto<br/>solute diffusion]
    I --> J[auxiliar: mobility M0]
    J --> K{output interval?}
    K -->|yes| L[diagnostics + output + timing/log]
    K -->|no| M[swap: old <- new]
    L --> M
    M --> N{time >= stoptime?}
    N -->|no| F
    N -->|yes| O[end]
```

---

## 📁 Repository layout

| Path | Description |
|---|---|
| `source/principal.f90` | Main program: time loop, CPU/GPU selection, resident data, profiling |
| `source/variaveis.f90` | Global variables module and noise generator (`declare target`) |
| `source/temperatura.f90` | Heat-equation *kernel* |
| `source/equacao_campo_fase.f90` | Phase-field equation *kernel* (cubic anisotropy) |
| `source/concentracao_soluto.f90` | Solute-diffusion *kernel* |
| `source/diagnosticos.f90` | Check reductions (L2, free energy, min/max, total solute) |
| `source/*_body.inc` | **Single-source** *kernel* bodies (shared by CPU/GPU) |
| `source/entrada.f90` / `saida.f90` | Configuration input / result output (Tecplot) |
| `source/auxiliar.f90` / `W0_E0.f90` | Mobility `M0` and parameters `W0`, `E0` |
| `entrada.dat` | Configuration file (physical parameters, grid, time) |
| `phasefield_gpu.sh` | Build + run on an NVIDIA GPU with `nvfortran` (WSL2) |
| `compile_gpu.bat` / `compile.bat` | Windows builds (Intel `ifx`, Intel GPU / CPU) |
| `tecplot/` | Tecplot macros that make the 3D figures (red/blue phase and Cu) |
| `docs/run6/` | 3D columnar dendrites with the 2D default values: `entrada.dat` of each stage, figures, guide to reproduce |
| `casos2D/` | Original 2D code (reference) |
| `registro_runs.md` | Log of all runs and results |

---

## 🔧 Requirements

| Target | Compiler | Notes |
|---|---|---|
| **CPU (OpenMP)** | Intel `ifx`, `gfortran`, `nvfortran`, LLVM `flang` | Any compiler with OpenMP |
| **NVIDIA GPU** | NVIDIA HPC SDK (`nvfortran`) | Recommended on Linux / **WSL2** |
| **Intel GPU** | Intel `ifx` | GPU with **fp64** support (iGPUs usually lack it) |

---

## 🚀 Build and run

### NVIDIA GPU (WSL2 + NVIDIA HPC SDK) — recommended

The `phasefield_gpu.sh` script **auto-detects** the HPC SDK version, the bundled
CUDA and the *compute capability* of your GPU.

```bash
cd /mnt/c/Users/ileao/OneDrive/Documentos/phasefield

bash phasefield_gpu.sh build      # build
bash phasefield_gpu.sh run 30     # run for 30 s (quick test)
bash phasefield_gpu.sh run        # full run (until stoptime; Ctrl-C to stop)
```

Confirmation that it is running on the GPU:

```
### GPU offload ENABLED -- 1 OpenMP target device(s) detected ###
```

> **Tip (WSL2):** the script already adds `/usr/lib/wsl/lib` to `LD_LIBRARY_PATH`
> (where `libcuda.so.1` lives). Without it, the *runtime* reports 0 devices and
> silently falls back to the CPU path.

### CPU (Intel ifx, Windows)

```bat
call setvars.bat          :: Intel oneAPI environment
call parallel_compile.bat :: builds phasefield3d_omp.exe (CPU OpenMP)
phasefield3d_omp.exe
```

### Force the CPU in a GPU binary

```bash
OMP_TARGET_OFFLOAD=DISABLED ./phasefield3d_gpu_wsl
```

---

## ⚙️ Configuration (`entrada.dat`)

The code reads **the first value of each line** (lines 1–3 are a header). The values
that follow are kept as a history of earlier runs, and the original is in
`entrada.dat.backup`. The repository `entrada.dat` is the one of **run6** (dendrites
in `docs/run6/`, Al-Cu alloy with the 2D code default values):

| Line | Parameter | Value (run6) | Note |
|---|---|---|---|
| 4 | `Tm` – melting temperature (K) | 933.3 | pure Al |
| 5 | `T0` – initial temperature (K) | 922 | liquidus TL(C0) = Tm − Me·C0 ≈ 920.8 K; adjust when continuing a run |
| 6 | `delta_H` – latent heat (J/m³) | 0.891×10⁹ | |
| 7 | `E0` – gradient coefficient ((J/m)^½) | 1.055×10⁻³ | recomputed in `W0_E0.f90` from `Sigma` and the interface thickness |
| 8 | `W0` – barrier height (J/m³) | 673.2×10³ | recomputed in `W0_E0.f90` |
| 9 | `M0` – mobility (m³/J s) | 1.9×10⁻³ | recomputed in `auxiliar.f90` (thin interface) |
| 10–11 | `D_s`, `D_l` – thermal diffusivity (m²/s) | 6.59×10⁻⁵ / 3.24×10⁻⁵ | |
| 12–13 | `Cps`, `Cpl` – specific heat (J/m³K) | 2.93×10⁶ / 2.63×10⁶ | |
| 14–16 | `Nx`, `Ny`, `Nz` | 340, 340, 700 | 51×51×105 µm; ~4.4 GB on the GPU |
| 17–19 | `dy`, `dx`, `dz` (m) | 1.5×10⁻⁷ | |
| 20 | `small` | 10⁻²³ | avoids division by zero |
| 21 | `ANI` – number of tips | 4 | cubic anisotropy (4-fold) |
| 22 | `it_max` | 10⁹ | the run ends at `stoptime` |
| 23 | `AAA` – noise amplitude | 0.03 | referred to the 2D dt; the code prints the effective AAA (0.02) |
| 24 | `Teta_0` – preferred direction (rad) | 0 | |
| 25 | `DELTA_EPSLON` – anisotropy strength | 0.03 | |
| 26 | `DELTA_T` (s) | 1.5×10⁻⁷ | **not used**: the code uses dt = dx²/(7.5·D_liq) (`entrada.f90`) |
| 27–28 | `D_sol`, `D_liq` – solute diffusivity (m²/s) | 3×10⁻¹³ / 3×10⁻⁹ | |
| 29 | `Ke` – partition coefficient | 0.14 | |
| 30 | `Me` – liquidus slope (K/mole fraction) | 640 | |
| 31 | `Vm` – molar volume (m³/mol) | 1.13×10⁻⁵ | |
| 32 | `R` – gas constant | 8.31451 | |
| 33 | `C0` – initial concentration (mole fraction) | 0.0196 | ~1.96 % Cu |
| 34 | `Thin_Interface` | 4 | interface thickness = 4·dx |
| 35 | `Sigma` – interface energy (J/m²) | 0.093 | |
| 36 | `Beta` | 1 | used in the `M0` calculation |
| 37 | `ajuste` | 2 | factor in `E0` and `M0` |
| 38 | `stoptime` (s) | 0.085 | physical stop time |
| 39 | output interval (steps) | 7500 | ~7.5 ms; ~7.8 GB per file on this grid |
| 40 | `TP` – isothermal temperature (K) | 905 | only used with rate = 0 on line 42 |
| 41 | `tipo_inicial  R_semente` | `3  0` | 0 = planar front (j≤4), 1 = central spherical seed, 2 = 1/8 seed in the corner, 3 = planar front at the base growing in +z, 4 = continuation from `restart.dat` (the 2nd value is then the shift in layers, see below); for seeds, the 2nd value is the radius in cells |
| 42 | `taxa  varreduras` | `19.84  2` | continuous cooling TP = T0 − rate·t (K/s), as in 2D; 2 phase sweeps per step, as in 2D |
| 43 | `h_quintico  ruido_tipo` | `0  0` | h(φ): 1 = quintic, 0 = cubic (2D); noise: 0 = cell-by-cell with positive mean (2D), 1 = zero mean, 2 = smooth |
| 44 *(optional)* | `ternario  G_z` | absent | `ternario` branch: 1 = non-dilute ternary alloy (`ternario.dat`), with gradient G_z (K/m). See [ternario/README.md](ternario/README.md) |
| 45 *(optional)* | `energia  [tau]` | absent | `energia` branch: 1 = global energy balance (latent heat), 2 = relativistic wave with τ (s). See [energia/README.md](energia/README.md) |
| 46 *(optional)* | `periodico  topo_nominal` | absent | ternary only: 1 = periodic boundaries in x and y; 1 = restart top with the nominal composition |

The `entrada.dat` files of the run6 continuations (run6b, run6c) are in `docs/run6/`;
only lines 5, 38 and 41 change.

### Continuing a run (`tipo_inicial = 4`) and moving frame

1. Copy an output file to `restart.dat` in the run folder (a symbolic link works).
2. On line 41 use `4  K`, where `K` is the number of layers discarded at the base.
   The domain "moves up" by `K·dz`; the `K` top layers are filled with liquid at the
   concentration of the last plane. With `K = 0` it is a plain continuation.
3. Set `T0` (line 5) to the temperature at the restart time,
   `T0 = T0_original − rate · t`, and `stoptime` (line 38) to the remaining time.

The step counter restarts at 1. Real time = restart time + t;
real z = z + sum of the shifts. The noise is deterministic (`pseudo_random(i,j,k,it)`),
so the same sources, `entrada.dat` and restart points reproduce the same result.

---

## 📤 Output

- **Fields** → `output/saida_<IT>_time_<t>s.dat` in **Tecplot `POINT`** format
  (columns `X, Y, Z, PhaseField, Temp, Conc_Solute`).
  ⚠️ Each *snapshot* is large (~1–2 GB for grids of ~10⁷ points).
- **Performance** → `performance_log.txt`, which **accumulates** the record of all
  output intervals of the run (header, diagnostics and *timing* block).

Example of the summary printed at each output:

```text
--------------------------------------------------------
Output Number          : 1
Simulation Time        : 0.0001
Iteration              : 501
Execution Device       : GPU (OpenMP target offload)
GPU Device ID          : 0
Available Devices      : 1
OpenMP Threads         : 20
Elapsed Time           : 42.18 s
Time Since Last Output : 4.03 s
Average Time/Step      : 0.084 s
Completed              : 0.02 %
Estimated Remaining    : 2727151.0 s
--------------------------------------------------------
```

---

## 📊 3D figures in Tecplot

The figures in `docs/run6/` are made by the macros in [`tecplot/`](tecplot/)
(Tecplot 360 EX 2017 R2), in batch mode:

| Macro | Figure |
|---|---|
| `tecplot/dendrita_wbm_fase.mcr` | **Red** solid (iso-surface φ = 0.5) and walls x = 0, y = 0 coloured by PhaseField (**blue** = liquid) |
| `tecplot/dendrita_wbm.mcr` | Same iso-surface coloured by the Cu concentration |

**How the red/blue figure is built** (`dendrita_wbm_fase.mcr`):

1. Loads the file as `Cartesian3D` (variable 4 = PhaseField, 6 = Conc_Solute).
2. **Red solid**: iso-surface at PhaseField = 0.5 (the interface), painted with a solid
   colour rather than the contour, with Gouraud lighting, which gives the relief of the arms:
   ```
   $!IsoSurfaceAttributes 1  Isovalue1 = 0.5
   $!IsoSurfaceAttributes 1  Contour { Show = No }
   $!IsoSurfaceAttributes 1  Shade { Show = Yes  Color = Red  UseLightingEffect = Yes }
   $!IsoSurfaceAttributes 1  Effects { LightingEffect = Gouraud }
   ```
3. **Blue walls**: two *slices* at x = 0 and y = 0 with a PhaseField *flood* from 0 to 1
   (21 levels): liquid blue, solid red; the light-blue band near the tips is the
   diffuse interface layer.
4. View PSI = 65°, Theta = 215°, `View Fit`, exports a 2000 px PNG.

**Usage:**

1. Windows Tecplot cannot read WSL: copy the output file to a Windows folder,
   for example `cp ~/run/output/saida_*7501_* /mnt/c/pf_resultados/saida_wbm.dat`.
2. Set `|ARQ|` (input file) and `|PNG|` (image) at the top of the macro.
3. Run:
   ```bat
   "C:\Program Files\Tecplot\Tecplot 360 EX 2017 R2\bin\tec360.exe" -b -p tecplot\dendrita_wbm_fase.mcr
   "C:\Program Files\Tecplot\Tecplot 360 EX 2017 R2\bin\tec360.exe" -b -p tecplot\dendrita_wbm.mcr
   ```
   or from the interface: *Scripting → Play Macro/Script*.

For the 340×340×700 grid each file is ~7.8 GB of text and each figure takes ~40 min.

---

## 🔬 Physical model

- **Phase field** with **cubic (4-fold)** anisotropy expressed directly from
  `grad(phi)` — a 3D generalisation of Kobayashi's 2D formulation.
- **Solute** with a phase-dependent partition model (`Ke`) and different
  diffusivities in solid and liquid.
- **Temperature** from the heat equation with a latent-heat release source term
  at the interface.
- **Finite-difference** discretisation with **Jacobi (double-buffer)** update —
  every point is independent, which makes the *kernels* safe to parallelise on
  CPU and GPU.

---

## ⚠️ Notes

- Running from `/mnt/c` (OneDrive) in WSL is slow because of the 9p *bridge* and
  OneDrive syncing. For performance, copy the project to the native Linux file
  system (`~/`) and run from there.
- Intel iGPUs without hardware `fp64` **cannot** run these *kernels* (all are
  double precision).

---

## 📜 License

Choose the desired license (e.g. add a `LICENSE` file).
