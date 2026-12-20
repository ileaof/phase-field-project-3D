module variaveis

double precision::               Tm, delta_H, E0, W0, M0, D,D_l,D_s, Cp_l,Cp_s,  ANI, DELTA_EPSLON, DELTA_T, T, D_sol, D_liq, D_soluto_C,dif_conc
double precision, allocatable :: phase_field_old(:,:),phase_field_new(:,:),XC(:,:), YC(:,:), TNEW(:,:),TOLD(:,:), DPP(:,:),conc_soluto_new(:,:), conc_soluto_old(:,:)
double precision, allocatable :: TETA_0(:,:,:)
double PRECISION, allocatable :: T_(:,:)
double precision              :: XX, YY,XL1,YL1, h, h_E, h_W, h_N, h_S, CSP, CSN, CSS, CSE, CSW, CLP, CLN, CLS, CLE, CLW, Cl_eq, Cs_eq, Vm, R
double precision::               dx, dy, PHIy_E, PHIx_E, TETA_E , EPSLON_E_LINHA, EPSLON_E, PHIy_W, Me, C0,InvDX,InvDY
double precision::               PHIx_W, TETA_W, EPSLON_W_LINHA, EPSLON_W, PHIy_N, PHIx_N, TETA_N, EPSLON_N_LINHA,Hphi
double precision::               EPSLON_N, PHIy_S, PHIx_S, TETA_S, EPSLON_S_LINHA, EPSLON_S, g_linha, h_linha, PHI, small, AA, BB, CC, DD, EE, FF, GG                
double precision::               PP,PN,PS,PE,PW,PNW,PSW,PNE,PSE,PPNEW, AAA,ruidos, FONTE, TNEW1, T0, TE, TP, TW, TS, TN, CPP, CPS, CPN, CPW, CPE
double precision::               GAMA_P, GAMA_S, GAMA_N, GAMA_W, GAMA_E, GAMAn, GAMAw, GAMAe, GAMAs, c_new, Thin_Interface, Lambda
integer ::                        i,j, Nx, Ny, it_max,it,E_R,NYF,n
integer ::                       WriteFileD_timeCounter
real            ::               ran, Ke,time, Sigma, Beta, ajuste,teta_1, ran_1, teta_2,ran_2 
real            ::               teta_3,ran_3,ran_0,av,D1,D2,TX

double precision             ::               stoptime   
character(len=10) ::             text
character(len=14) ::             text2
character(len=38) ::             text3
! casoE: equacao da energia por balanco global (linha opcional apos a de escrita):
! energia = 1 -> T uniforme, cp dT/dt = -cp*19,84 K/s + L d<h>/dt
integer ::                       energia = 0
! casoE: ruido da fase, linha opcional apos a da energia: 0 = media positiva (original), 1 = media zero
integer ::                       ruido_tipo = 0
double precision ::              hm_ant = 0.d0, hm_novo, cp_m
! energia = 2: onda relativistica no balanco global, tau_T T'' + T' = -19,84 + (L/cp) d<h>/dt
double precision ::              tau_T = 0.d0, dTdt_en = 0.d0, F_en, e_en

! ---------------------------------------------------------------------------
! casoT: liga ternaria nao diluida, o mesmo modelo do codigo 3D (source/ternario.f90),
! para comparar 2D x 3D como no binario. Linhas opcionais apos a do ruido:
!   "ternario G"           1 = ternario (dados em ternario.dat), G = gradiente (K/m), T(y) = TP + G*y
!   "taxa h_quintico"      TP = T0 - taxa*t (K/s; ausente = 19,84 do original); h(phi) 1 = quintico
!   "reinicio K"           1 = continua de restart.dat (saida 2D ternaria, mesma malha),
!                          descartando K linhas na base (referencial movel, como o 3D)
! Com a linha ternario ausente ou 0, o programa e o casoE (binario original).
! ---------------------------------------------------------------------------
integer :: ternario = 0, h_quintico = 0, reinicio = 0, j_desl = 0
double precision :: G_z = 0.d0, taxa_resfr = 19.84d0
integer, parameter :: NTAB = 32
integer :: nT1 = 0, nT2 = 0, nk1 = 0, nk2 = 0
double precision :: xT1(NTAB), yT1(NTAB), xT2(NTAB), yT2(NTAB)
double precision :: xk1(NTAB), yk1(NTAB), xk2(NTAB), yk2(NTAB)
double precision :: Tshift = 0.d0
double precision :: x0_1, x0_2, Dliq_1, Dliq_2, Dsol_1, Dsol_2, dS_v
double precision, allocatable :: conc2_old(:,:), conc2_new(:,:), tmp_cl(:,:), tmp_cs(:,:)
! ---------------------------------------------------------------------------
! escoamento_ter: escoamento termossolutal (Stokes-Brinkman, modulo escoamento, o mesmo do escoamento_bin).
! Linha opcional apos a do reinicio:
!   "liga N gx gy beta_T beta_Cu beta_Nb H W nu [U_topo]"
!   liga = 1 liga; N = passos da fase por passo do escoamento; (gx, gy) gravidade (m/s2; direcional
!   horizontal: gx = -9,81, gy = 0); beta_T (1/K); beta_Cu, beta_Nb por FRACAO MASSICA (negativos =
!   mais denso); H, W da penalizacao de Brinkman; nu (m2/s); U_topo = topo deslizante em +x (m/s).
! Sem a linha (ou liga = 0): resultado igual ao casoT.
! ---------------------------------------------------------------------------
integer :: esc_liga = 0, esc_N = 100
double precision :: esc_gx = -9.81d0, esc_gy = 0.d0, esc_bT = 1.17d-4, esc_bC1 = -0.9d0, esc_bC2 = -0.76d0
double precision :: esc_H = 60.d0, esc_W = 1.66d-6, esc_nu = 5.417d-7, esc_U = 0.d0
double precision, parameter :: M_Al = 26.9815d0
! massas molares dos solutos 1 e 2 (g/mol): ultima linha opcional do ternario.dat; padrao Cu e Nb
double precision :: M_1 = 63.546d0, M_2 = 92.906d0
! ---------------------------------------------------------------------------
! escoamento_ter: fechamento eutetico (eutetico2d.f90). Linha opcional "eutetico 1 mu dTn";
! tabelas T_Si(x1,x2) e T_theta(x1,x2) em eutetico.dat. Desligado: resultado igual ao anterior.
! ---------------------------------------------------------------------------
integer :: eutetico = 0, nE1 = 0, nE2 = 0
double precision :: mu_eut = 1.21d-4, dTn_eut = 2.d0, Vmax_eut = 0.d0, Gam_eut = 0.d0, del_eut = 0.d0
integer, parameter :: NEMAX = 40
double precision :: xE1(NEMAX), xE2(NEMAX), TSi_tab(NEMAX,NEMAX), Tth_tab(NEMAX,NEMAX)
double precision, allocatable :: psi_old(:,:), psi_new(:,:)
! source_gpu: tabelas e funcoes usadas nos kernels (o gfortran sem offload ignora; resultado na CPU igual)
!$omp declare target(nT1,nT2,nk1,nk2,xT1,yT1,xT2,yT2,xk1,yk1,xk2,yk2,Tshift,h_quintico)
!$omp declare target(nE1,nE2,xE1,xE2,TSi_tab,Tth_tab)

! escoamento_ter: paralelo = 1 (linha opcional "paralelo 1") -> fase por Jacobi com OpenMP e ruido sem
! estado (ruido_hash); 0 = laco serial original (Gauss-Seidel, random_number), bit a bit igual ao anterior.
integer :: paralelo = 0

contains

! Ruido uniforme em [0,1) funcao so de (i, j, passo, varredura): hash inteiro de 32 bits ("lowbias"),
! sem estado, entao o resultado nao depende da ordem nem do numero de threads.
pure function ruido_hash(ii, jj, itt, nn) result(r)
implicit none
integer, intent(in) :: ii, jj, itt, nn
real :: r
integer(8) :: x
integer(8), parameter :: M32 = 4294967295_8, K = 73244475_8
integer :: m
!$omp declare target
x = int(itt,8)*2_8 + int(nn,8) + 1013904223_8
do m = 1, 3
  if (m == 2) x = x + int(jj,8)*40503_8
  if (m == 3) x = x + int(ii,8)*69069_8
  x = iand(x, M32)                                   ! mistura "lowbias" de 32 bits
  x = iand(ieor(ishft(x,-16), x)*K, M32)
  x = iand(ieor(ishft(x,-16), x)*K, M32)
  x = ieor(ishft(x,-16), x)
end do
r = real(dble(x)/4294967296.d0)
end function ruido_hash

! Liquidus da segunda fase (max de T_Si e T_theta) na composicao do liquido; bilinear, extremos fixos.
pure function T_seg(x1, x2) result(T2)
implicit none
!$omp declare target
double precision, intent(in) :: x1, x2
double precision :: T2, u, w, a1, a2
integer :: a, b
a = 1 ; b = 1
do while (a < nE1-1 .and. x1 > xE1(a+1))
  a = a + 1
end do
do while (b < nE2-1 .and. x2 > xE2(b+1))
  b = b + 1
end do
u = max(0.d0, min(1.d0, (x1-xE1(a))/(xE1(a+1)-xE1(a))))
w = max(0.d0, min(1.d0, (x2-xE2(b))/(xE2(b+1)-xE2(b))))
a1 = (1-u)*(1-w)*TSi_tab(a,b) + u*(1-w)*TSi_tab(a+1,b) + (1-u)*w*TSi_tab(a,b+1) + u*w*TSi_tab(a+1,b+1)
a2 = (1-u)*(1-w)*Tth_tab(a,b) + u*(1-w)*Tth_tab(a+1,b) + (1-u)*w*Tth_tab(a,b+1) + u*w*Tth_tab(a+1,b+1)
T2 = max(a1, a2)
end function T_seg

! Interpolacao linear numa tabela crescente xt(1:n); fora do intervalo usa o extremo.
pure function interp_tab(x, n, xt, yt) result(y)
implicit none
!$omp declare target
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

pure function k_ter(x, comp) result(kk)
implicit none
!$omp declare target
double precision, intent(in) :: x
integer, intent(in) :: comp
double precision :: kk
if (comp == 1) then
  kk = interp_tab(x, nk1, xk1, yk1)
else
  kk = interp_tab(x, nk2, xk2, yk2)
end if
end function k_ter

! Composicao do liquido (KKS): c = cl*[1 + (k(cl)-1) h], por ponto fixo (igual ao 3D).
pure function cl_ter(c, hh, comp) result(cl)
implicit none
!$omp declare target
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

pure function T_liq(x1, x2) result(TL)
implicit none
!$omp declare target
double precision, intent(in) :: x1, x2
double precision :: TL
TL = interp_tab(x1, nT1, xT1, yT1) + interp_tab(x2, nT2, xT2, yT2) - Tshift
end function T_liq

pure function h_de(p) result(hh)
implicit none
!$omp declare target
double precision, intent(in) :: p
double precision :: hh
if (h_quintico == 1) then
  hh = p**3*(10.d0-15.d0*p+6.d0*p*p)
else
  hh = p*p*(3.d0-2.d0*p)
end if
end function h_de



end module variaveis




  




