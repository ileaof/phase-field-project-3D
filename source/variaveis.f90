module variaveis

double precision::               Tm, delta_H, E0, W0, M0, D,D_l,D_s, Cp_l,Cp_s,  ANI, DELTA_EPSLON, DELTA_T, T, D_sol, D_liq, D_soluto_C,dif_conc
double precision, allocatable :: phase_field_old(:,:,:),phase_field_new(:,:,:),XC(:,:,:), YC(:,:,:), ZC(:,:,:), TNEW(:,:,:),TOLD(:,:,:), DPP(:,:,:),conc_soluto_new(:,:,:), conc_soluto_old(:,:,:)
double PRECISION, allocatable :: T_(:,:,:)
double precision              :: XX, YY,XL1,YL1,ZL1, h, h_E, h_W, h_N, h_S, h_T, h_B, CSP, CSN, CSS, CSE, CSW, CST, CSB, CLP, CLN, CLS, CLE, CLW, CLT, CLB, Cl_eq, Cs_eq, Vm, R
double precision::               dx, dy, dz, Me, C0,InvDX,InvDY,InvDZ,Hphi
double precision::               g_linha, h_linha, PHI, small, AA, GG
double precision::               PP,PN,PS,PE,PW,PT,PB,PPNEW, AAA,ruidos, FONTE, TNEW1, T0, TE, TP, TW, TS, TN, TT, TB, CPP, CPS, CPN, CPW, CPE, CPT, CPB
double precision::               GAMA_P, GAMA_S, GAMA_N, GAMA_W, GAMA_E, GAMA_T, GAMA_B, GAMAn, GAMAw, GAMAe, GAMAs, GAMAt, GAMAb, c_new, Thin_Interface, Lambda
! ---- cubic (quartic) 3D anisotropy locals: gradient components + eps/cross-terms at the
! six face-neighbor points (E,W,N,S,T,B), evaluated with the same wide/narrow centered
! finite-difference pattern the 2D code used for the angle-based epsilon at each face.
! The diagonal (variable-coefficient Laplacian) and cross (mixed-derivative) parts are
! assembled with the same narrow-difference / corner-weighted pattern as the original 2D
! AA/BB/CC/DD/EE terms (verified by direct numerical cross-check against the 2D formula),
! now with three cross-plane terms (xy,yz,zx) instead of one.
double precision::               K_aniso, Cross_xy, Cross_yz, Cross_zx
double precision::               phix_E, phiy_E, phiz_E, Q_E, S4_E, eps_E, exy_E, eyz_E, ezx_E
double precision::               phix_W, phiy_W, phiz_W, Q_W, S4_W, eps_W, exy_W, eyz_W, ezx_W
double precision::               phix_N, phiy_N, phiz_N, Q_N, S4_N, eps_N, exy_N, eyz_N, ezx_N
double precision::               phix_S, phiy_S, phiz_S, Q_S, S4_S, eps_S, exy_S, eyz_S, ezx_S
double precision::               phix_T, phiy_T, phiz_T, Q_T, S4_T, eps_T, exy_T, eyz_T, ezx_T
double precision::               phix_B, phiy_B, phiz_B, Q_B, S4_B, eps_B, exy_B, eyz_B, ezx_B
double precision::               PNE, PSE, PNW, PSW, PNT, PNB, PST, PSB, PET, PEB, PWT, PWB
integer ::                        i,j,k, Nx, Ny, Nz, it_max,it,E_R,NYF,n
integer ::                       WriteFileD_timeCounter
real            ::               ran, Ke,time, Sigma, Beta, ajuste,teta_1, ran_1, teta_2,ran_2
real            ::               teta_3,ran_3,ran_0,av,D1,D2,TX

double precision             ::               stoptime
! taxa_resfr  : resfriamento continuo como no 2D, TP = T0 - taxa_resfr*t [K/s] (0 = TP fixo)
! n_varreduras: atualizacoes da fase por passo de tempo (o 2D faz 2, laco Do N=1,2)
double precision             ::               taxa_resfr
integer                      ::               n_varreduras
! h_quintico: 1 = h(phi) quintico (WBM), 0 = cubico (codigo 2D original)
! ruido_tipo: 0 = celula a celula, media positiva (codigo 2D original)
!             1 = celula a celula, media zero
!             2 = suave (grade grossa interpolada), media zero
integer                      ::               h_quintico, ruido_tipo
character(len=10) ::             text
character(len=14) ::             text2
character(len=38) ::             text3

! Runtime GPU-offload switch. Set once in principal.f90 from omp_get_num_devices():
! .true.  -> compute-heavy kernels run as OpenMP target regions on the accelerator;
! .false. -> the pre-existing CPU OpenMP (!$omp parallel do) paths run unchanged.
! Declared here (module scope) so every kernel subroutine sees the same value without
! having to thread it through argument lists.
logical :: use_gpu = .false.

! declare target (named form, in the module specification part): emit a DEVICE
! version of pseudo_random so it can be CALLed from inside the GPU target regions
! (phase-field and solute noise). It is a self-contained integer/bit-mixing pure
! function -- no I/O, no module state, no host-only intrinsics -- so it is safe and
! reproducible on the accelerator, and race-free when evaluated concurrently.
!$omp declare target(pseudo_random)
!$omp declare target(ruido_suave)

! Ruido suave da equacao de fase: sorteado a cada LR_RUIDO celulas e renovado a
! cada TR_RUIDO passos (ver ruido_suave). Testado no 2D (casos N/O).
integer, parameter :: LR_RUIDO = 6, TR_RUIDO = 20

! ---------------------------------------------------------------------------
! Ligas ternarias nao diluidas (entrada.dat linha 44: ternario = 1; dados em
! ternario.dat). Solvente Al; soluto 1 = conc_soluto_* (Cu), soluto 2 = conc2_* (Nb).
! Termodinamica de ligas tecnicas (Eiken, Boettger e Steinbach, PRE 73 (2006) 066122):
!   forca motriz  dS_v*[T_L(cl_1,cl_2) - T],
!   particao KKS  c_i = cl_i*[1 + (k_i(cl_i)-1) h],  cs_i = k_i(cl_i)*cl_i,
! com T_L e k_i em tabelas lineares por partes (CALPHAD, fracao molar), validas
! fora do limite diluido. Com ternario = 0 nada disto e usado (binario do main).
! ---------------------------------------------------------------------------
integer :: ternario = 0
! G_z: gradiente termico congelado (K/m) no modo ternario, T(z) = TP + G_z*z.
double precision :: G_z = 0.d0
! Equacao da energia por balanco global (linha opcional 45 do entrada.dat):
! energia = 1 -> T uniforme no dominio, cp dT/dt = -cp*taxa + L d<h>/dt
! (extracao de calor rho*cp*taxa; calor latente delta_H liberado pela solidificacao).
integer :: energia = 0
double precision :: hm_ant = 0.d0
! energia = 2: equacao de onda (relativistica, fonte sem tau*dS/dt) no balanco global,
! tau_T Tddot + Tdot = -taxa + (L/cp) d<h>/dt ; dTdt_en = Tdot (variavel auxiliar).
double precision :: tau_T = 0.d0, dTdt_en = 0.d0
! Linha opcional 46 (ternario): periodico = 1 -> contorno periodico em x e y (fase e
! solutos, periodo n-4 nos dois campos); topo_nominal = 1 -> no restart com deslocamento,
! as camadas novas do topo recebem a composicao nominal (x0_1, x0_2) em vez da ultima camada.
integer :: periodico = 0, topo_nominal = 0
! Linha opcional 47: fator_fase -> a fase avanca M0*DELTA_T*fator_fase por varredura e o ruido
! escala com sqrt(fator_fase). "1 varredura com fator 2" equivale a "2 varreduras com fator 1"
! (mesma mobilidade efetiva e mesma variancia do ruido por passo), pela metade do custo.
double precision :: fator_fase = 1.d0
integer, parameter :: NTAB = 32
integer :: nT1 = 0, nT2 = 0, nk1 = 0, nk2 = 0
double precision :: xT1(NTAB), yT1(NTAB), xT2(NTAB), yT2(NTAB)
double precision :: xk1(NTAB), yk1(NTAB), xk2(NTAB), yk2(NTAB)
double precision :: Tshift = 0.d0
!$omp declare target(nT1,nT2,nk1,nk2,xT1,yT1,xT2,yT2,xk1,yk1,xk2,yk2,Tshift)
double precision :: x0_1, x0_2, Dliq_1, Dliq_2, Dsol_1, Dsol_2, dS_v
double precision, allocatable :: conc2_old(:,:,:), conc2_new(:,:,:)
! tmp_cl, tmp_cs: particao KKS (cl, cs) por celula do soluto em difusao (rascunho).
double precision, allocatable :: tmp_cl(:,:,:), tmp_cs(:,:,:)
double precision :: C2P, CL2P, TLP
!$omp declare target(interp_tab)
!$omp declare target(k_ter)
!$omp declare target(cl_ter)
!$omp declare target(T_liq)

contains

! Interpolacao linear numa tabela crescente xt(1:n); fora do intervalo usa o extremo.
pure function interp_tab(x, n, xt, yt) result(y)
implicit none
double precision, intent(in) :: x, xt(NTAB), yt(NTAB)
integer, intent(in) :: n
double precision :: y
integer :: m
if (n < 2 .or. x <= xt(1)) then
  y = yt(1)
  return
end if
if (x >= xt(n)) then
  y = yt(n)
  return
end if
do m = 2, n
  if (x <= xt(m)) exit
end do
y = yt(m-1) + (yt(m)-yt(m-1))*(x-xt(m-1))/(xt(m)-xt(m-1))
end function interp_tab

! Coeficiente de particao do soluto comp (1 = Cu, 2 = Nb) na composicao do liquido x.
pure function k_ter(x, comp) result(kk)
implicit none
double precision, intent(in) :: x
integer, intent(in) :: comp
double precision :: kk
if (comp == 1) then
  kk = interp_tab(x, nk1, xk1, yk1)
else
  kk = interp_tab(x, nk2, xk2, yk2)
end if
end function k_ter

! Composicao do liquido (KKS) a partir da media c e de h(phi), com k = k(cl):
! c = cl*[1 + (k(cl)-1) h], resolvido por ponto fixo (k varia pouco com cl).
pure function cl_ter(c, hh, comp) result(cl)
implicit none
double precision, intent(in) :: c, hh
integer, intent(in) :: comp
double precision :: cl, kk
integer :: m
kk = k_ter(c, comp)
do m = 1, 2
  cl = c/(1.d0 + (kk-1.d0)*hh)
  kk = k_ter(cl, comp)
end do
cl = c/(1.d0 + (kk-1.d0)*hh)
end function cl_ter

! Superficie liquidus: duas secoes CALPHAD somadas (extrapolacao multi-binaria).
pure function T_liq(x1, x2) result(T)
implicit none
double precision, intent(in) :: x1, x2
double precision :: T
T = interp_tab(x1, nT1, xT1, yT1) + interp_tab(x2, nT2, xT2, yT2) - Tshift
end function T_liq

! Stateless, deterministic per-cell noise generator replacing "call random(ran)".
! No shared/mutable state -> race-free under OpenMP, and bit-reproducible regardless
! of thread count or scheduling, since each draw is a pure function of (i,j,k,it,salt)
! rather than of call order in a shared stream. "salt" decorrelates independent call
! sites (e.g. phase-field noise vs concentration noise) that share the same (i,j,k,it).
! Hash core is the MurmurHash3 64-bit finalizer (fmix64), combined with prime-multiplier
! mixing of the four integer inputs -- standard, well-tested bit-mixing constants.
pure function pseudo_random(i,j,k,it,salt) result(ran)
implicit none
integer, intent(in) :: i,j,k,it,salt
double precision :: ran
integer(kind=8) :: hval
integer(kind=8), parameter :: C1 = int(z'ff51afd7ed558ccd',8)
integer(kind=8), parameter :: C2 = int(z'c4ceb9fe1a85ec53',8)
integer(kind=8), parameter :: MASK63 = int(z'7fffffffffffffff',8)

hval = int(i,8)*2654435761_8 + int(j,8)*2246822519_8 + int(k,8)*3266489917_8 &
     + int(it,8)*668265263_8 + int(salt,8)*374761393_8 + 1_8
hval = ieor(hval, ishft(hval,-33))
hval = hval * C1
hval = ieor(hval, ishft(hval,-33))
hval = hval * C2
hval = ieor(hval, ishft(hval,-33))

ran = real(iand(hval, MASK63), 8) / real(MASK63, 8)

end function pseudo_random

! Ruido espacialmente suave em [0,1): valores de pseudo_random numa grade grossa
! (passo LR_RUIDO celulas), renovados a cada TR_RUIDO passos e interpolados
! trilinearmente. O ruido celula a celula enruga a interface na escala da malha;
! este perturba na escala dos bracos secundarios (~1 um) e deixa a superficie lisa.
pure function ruido_suave(i,j,k,it) result(r)
implicit none
integer, intent(in) :: i,j,k,it
double precision :: r, fx, fy, fz
integer :: i0, j0, k0, tb
i0 = i/LR_RUIDO ; j0 = j/LR_RUIDO ; k0 = k/LR_RUIDO ; tb = it/TR_RUIDO
fx = dble(mod(i,LR_RUIDO))/dble(LR_RUIDO)
fy = dble(mod(j,LR_RUIDO))/dble(LR_RUIDO)
fz = dble(mod(k,LR_RUIDO))/dble(LR_RUIDO)
r = (1.d0-fz)*( (1.d0-fy)*((1.d0-fx)*pseudo_random(i0,  j0,  k0,  tb,3) + fx*pseudo_random(i0+1,j0,  k0,  tb,3)) &
              +       fy *((1.d0-fx)*pseudo_random(i0,  j0+1,k0,  tb,3) + fx*pseudo_random(i0+1,j0+1,k0,  tb,3)) ) &
  +       fz *( (1.d0-fy)*((1.d0-fx)*pseudo_random(i0,  j0,  k0+1,tb,3) + fx*pseudo_random(i0+1,j0,  k0+1,tb,3)) &
              +       fy *((1.d0-fx)*pseudo_random(i0,  j0+1,k0+1,tb,3) + fx*pseudo_random(i0+1,j0+1,k0+1,tb,3)) )
end function ruido_suave

end module variaveis




  




