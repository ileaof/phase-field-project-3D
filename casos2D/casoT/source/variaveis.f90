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
! topo_nominal = 1 -> no reinicio com deslocamento, as linhas novas do topo recebem a composicao
! nominal (x0_1, x0_2) em vez da ultima linha do arquivo (linha opcional apos 'reinicio'; ausente = 0)
integer :: topo_nominal = 0
double precision :: G_z = 0.d0, taxa_resfr = 19.84d0
integer, parameter :: NTAB = 32
integer :: nT1 = 0, nT2 = 0, nk1 = 0, nk2 = 0
double precision :: xT1(NTAB), yT1(NTAB), xT2(NTAB), yT2(NTAB)
double precision :: xk1(NTAB), yk1(NTAB), xk2(NTAB), yk2(NTAB)
double precision :: Tshift = 0.d0
double precision :: x0_1, x0_2, Dliq_1, Dliq_2, Dsol_1, Dsol_2, dS_v
double precision, allocatable :: conc2_old(:,:), conc2_new(:,:), tmp_cl(:,:), tmp_cs(:,:)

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

! Composicao do liquido (KKS): c = cl*[1 + (k(cl)-1) h], por ponto fixo (igual ao 3D).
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

pure function T_liq(x1, x2) result(TL)
implicit none
double precision, intent(in) :: x1, x2
double precision :: TL
TL = interp_tab(x1, nT1, xT1, yT1) + interp_tab(x2, nT2, xT2, yT2) - Tshift
end function T_liq

pure function h_de(p) result(hh)
implicit none
double precision, intent(in) :: p
double precision :: hh
if (h_quintico == 1) then
  hh = p**3*(10.d0-15.d0*p+6.d0*p*p)
else
  hh = p*p*(3.d0-2.d0*p)
end if
end function h_de



end module variaveis




  




