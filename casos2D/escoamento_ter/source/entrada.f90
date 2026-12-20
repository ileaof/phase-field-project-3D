subroutine entrada

use variaveis

implicit none
double precision :: Teta0_inic
integer :: ios_en, ios_eu
character(len=256) :: linha_en

!open (unit=1,file='/Users/ileao/Documents/Phase_field/Al-Cu/source/entrada.dat')
open (unit=1,file='entrada.dat')

read (1,*)
read (1,*)
read (1,*)
read (1,*) Tm
read (1,*) T0
read (1,*) delta_H
read (1,*) E0
read (1,*) w0
read (1,*) M0
read (1,*) D_s
read (1,*) D_l
read (1,*) Cp_s
read (1,*) Cp_l
read (1,*) Nx
read (1,*) Ny
read (1,*) dy
read (1,*) dx
read (1,*) small
read (1,*) ANI
read (1,*) it_max
read (1,*) AAA
read (1,*) Teta0_inic
read (1,*) DELTA_EPSLON
read (1,*) DELTA_T
read (1,*) D_sol
read (1,*) D_liq
read (1,*) Ke
read (1,*) Me
read (1,*) Vm
read (1,*) R
read (1,*) C0
read (1,*) Thin_Interface
read (1,*) Sigma
read (1,*) Beta
read (1,*) ajuste
read (1,*) stoptime
read (1,*) WriteFileD_timeCounter
! casoE: linha opcional "energia" (1 = balanco global de energia; ausente/0 = original)
read (1,'(A)',iostat=ios_en) linha_en
if (ios_en /= 0) linha_en = '0'
read (linha_en,*,iostat=ios_en) energia, tau_T
if (ios_en /= 0) then
  tau_T = 0.d0
  read (linha_en,*,iostat=ios_en) energia
  if (ios_en /= 0) energia = 0
end if
! casoE: linha opcional seguinte = tipo de ruido (0 = media positiva, original; 1 = media zero)
read (1,'(A)',iostat=ios_en) linha_en
if (ios_en /= 0) linha_en = '0'
read (linha_en,*,iostat=ios_en) ruido_tipo
if (ios_en /= 0) ruido_tipo = 0
! casoT: linha opcional "ternario G" (G em K/m; T(y) = TP + G*y)
read (1,'(A)',iostat=ios_en) linha_en
if (ios_en /= 0) linha_en = '0'
read (linha_en,*,iostat=ios_en) ternario, G_z
if (ios_en /= 0) then
  G_z = 0.d0
  read (linha_en,*,iostat=ios_en) ternario
  if (ios_en /= 0) ternario = 0
end if
! casoT: linha opcional "taxa h_quintico" (taxa em K/s; ausente = 19,84 e h cubico, como no original)
read (1,'(A)',iostat=ios_en) linha_en
if (ios_en /= 0) linha_en = '19.84 0'
read (linha_en,*,iostat=ios_en) taxa_resfr, h_quintico
if (ios_en /= 0) then
  h_quintico = 0
  read (linha_en,*,iostat=ios_en) taxa_resfr
  if (ios_en /= 0) taxa_resfr = 19.84d0
end if
if (ternario /= 1) G_z = 0.d0

read (1,'(A)',iostat=ios_en) linha_en
if (ios_en /= 0) linha_en = '0 0'
read (linha_en,*,iostat=ios_en) reinicio, j_desl
if (ios_en /= 0) then
  reinicio = 0 ; j_desl = 0
end if
! escoamento_ter: linha opcional do escoamento (11 valores com U_topo, ou 10 sem)
read (1,'(A)',iostat=ios_en) linha_en
if (ios_en == 0) then
  if (index(adjustl(linha_en), 'eutetico') == 1) then
    read (linha_en(index(linha_en,'eutetico')+8:),*,iostat=ios_eu) eutetico, mu_eut, dTn_eut
    if (ios_eu /= 0) eutetico = 0
    ios_en = 1
  else if (index(adjustl(linha_en), 'paralelo') == 1) then
    read (linha_en(index(linha_en,'paralelo')+8:),*,iostat=ios_eu) paralelo
    if (ios_eu /= 0) paralelo = 0
    ios_en = 1
  else
  read (linha_en,*,iostat=ios_en) esc_liga, esc_N, esc_gx, esc_gy, esc_bT, esc_bC1, esc_bC2, esc_H, esc_W, esc_nu, esc_U
  if (ios_en /= 0) then
    esc_U = 0.d0
    read (linha_en,*,iostat=ios_en) esc_liga, esc_N, esc_gx, esc_gy, esc_bT, esc_bC1, esc_bC2, esc_H, esc_W, esc_nu
  end if
  end if
end if
if (ios_en /= 0) esc_liga = 0
! escoamento_ter: linha opcional do eutetico ("eutetico 1 mu dTn"), procurada nas linhas restantes
do
  read (1,'(A)',iostat=ios_eu) linha_en
  if (ios_eu /= 0) exit
  if (index(adjustl(linha_en), 'eutetico') == 1) then
    read (linha_en(index(linha_en,'eutetico')+8:),*,iostat=ios_eu) eutetico, mu_eut, dTn_eut
    if (ios_eu /= 0) eutetico = 0
  else if (index(adjustl(linha_en), 'paralelo') == 1) then
    read (linha_en(index(linha_en,'paralelo')+8:),*,iostat=ios_eu) paralelo
    if (ios_eu /= 0) paralelo = 0
  end if
  ios_eu = 0
end do
if (paralelo == 1) write(*,"('paralelo: fase por Jacobi com OpenMP, ruido sem estado')")
if (esc_liga == 1) write(*,"('escoamento: N = ',I0,'  g = (',F8.3,',',F8.3,')  beta_T = ',ES10.3,'  beta_Cu = ',F7.3, &
     & '  beta_Nb = ',F7.3,'  H = ',F7.2,'  W = ',ES10.3,'  nu = ',ES10.3,'  U_topo = ',ES10.3)") &
     esc_N, esc_gx, esc_gy, esc_bT, esc_bC1, esc_bC2, esc_H, esc_W, esc_nu, esc_U


close (unit=1)
if (ternario == 1) call ler_ternario   ! define C0 = x0_1, Ke = k1(x0), D_liq = max(D_l) antes do dt

write(*,"(/,'### Dados de Entrada ###',/)")
write(*,"('Tm = ',F12.2,' K')")Tm 
write(*,"('T0 = ',F12.2,' K')")T0
write(*,"('delta_H = ',E12.6,' J/m^3')")delta_H 
write(*,"('E0 = ',E12.6,' -')")E0 
write(*,"('w0 = ',E12.6,' -')")w0 
write(*,"('M0 = ',E12.6,' -')")M0
write(*,"('D_s = ',E12.6,' m^2/s')")D_s 
write(*,"('D_l = ',E12.6,' m^2/s')")D_l 
write(*,"('Cp_s = ',E12.6,' J/kg.K')")D_s 
write(*,"('Cp_l = ',E12.6,' J/kg.K')")D_l 
write(*,"('Nx = ',I5,' -')")Nx 
write(*,"('Ny = ',I5,' -')")Ny 
write(*,"('dy = ',E12.6,' m')")dy 
write(*,"('dx = ',E12.6,' m')")dx 
write(*,"('small = ',E12.6,' -')")small 
write(*,"('ANI = ',E12.6,' -')") ANI
write(*,"('it_max = ',I10,' -')") it_max
write(*,"('ANI = ',E12.6,' -')") ANI
write(*,"('AAA = ',F12.4,' -')") AAA
write(*,"('Theta0_inic = ',F12.4,' -')")Teta0_inic
write(*,"('DELTA_EPSLON = ',F12.4,' -')")DELTA_EPSLON
write(*,"('DELTA_t = ',E12.4,' s')")DELTA_t
write(*,"('D_sol = ',E12.4,' m^2/s')")D_sol
write(*,"('D_liq = ',E12.4,' m^2/s')")D_liq
write(*,"('Ke = ',F12.4,' -')")Ke
write(*,"('Me = ',F12.4,' K/mol')")Me
write(*,"('Mv = ',E12.4,' m^3/mol')")Vm
write(*,"('R = ',F12.5,' J/mol K')")R
write(*,"('C0 = ',F12.5,' molar fraction')")C0
write(*,"('Thin_Interface = ',F12.3,' molar fraction')")Thin_Interface
write(*,"('Sigma = ',F12.3,' J/m^2')")Sigma
write(*,"('ajuste',F12.3,' -')")ajuste
write(*,"('stoptime',F12.3,' s')")stoptime
write(*,"('WriteFileD_timeCounter',I4,' -')")WriteFileD_timeCounter
if (energia == 2) write(*,"('Energia: onda (relativistica), tau = ',ES10.3,' s')") tau_T
if (ruido_tipo == 1) write(*,"('Ruido da fase: media zero')")
if (energia >= 1) write(*,"('Energia: balanco global, L/cp = ',F8.2,' K (cp liquido), extracao = 19,84 K/s')") delta_H/Cp_l

write(*,"(/,'### Fim Leitura de Entrada de Dados ###',/)")


!Ke = 2*Ke  xxxxxxx     BOA FIGURA PARA O TRABALHO  xxxxxxxxxxxxxxxxxxxxxxxxxx
! Ke = 0.001*Ke
! D_liq=2D0*D_liq

!Me = 1.2d0*Me


!============CALCULO DA ESPESSURA DA MALHA========================================================
   XL1 = DX*NX ; YL1= DY*NY
!============CALCULO DA ESPESSURA DA INTERFACE====================================================
    LAMBDA = Thin_Interface*dx
    DELTA_T = (DX*DX)/(5.d0*D_LIQ)
    !DELTA_T = (DX*DX)/(10*D_LIQ)




!========CALCULO DO DT PARA CONDIÇÃO DE CONVERGENCIA==============================================
  !DELTA_T=0.3*((XL1/NX)*(XL1/NX))/D   !CRITÉRIO DE CONVERGÊNCIA    
!============CALCULO DA ESPESSURA DA MALHA========================================================




!call random(ran_0)
!TETA_0          =   0.d0   !ran_0  
!!call random(ran_1)
!!TETA_1          =   0.785398163d0 !ran_1  
!!call random(ran_2)
!!TETA_2          =   ran_2  
!!call random(ran_3)
!!TETA_3          =   ran_3  




!=======================Dimensionalizando os vetores================================

allocate(phase_field_old(1:Nx, 1:Ny),phase_field_new(1:Nx, 1:Ny), TETA_0(1:NX,1:NY,1:2))
allocate( T_(1:Nx,1:Ny))
allocate(xc(1:Nx, 1:Ny),yc(1:Nx, 1:Ny),DPP(1:Nx, 1:Ny),TOLD(1:Nx, 1:Ny),TNEW(1:Nx, 1:Ny))
allocate(conc_soluto_new(1:Nx, 1:Ny), conc_soluto_old(1:Nx, 1:Ny))
teta_0=Teta0_inic
!allocate(phase_field_old(1:Nx, 1:1000),phase_field_new(1:Nx, 1:1000))
!allocate(xc(1:Nx, 1:1000),yc(1:Nx, 1:1000),DPP(1:Nx, 1:1000),TOLD(1:Nx, 1:1000),TNEW(1:Nx, 1:1000))
!allocate(conc_soluto_new(1:Nx, 1:1000), conc_soluto_old(1:Nx, 1:1000))



!============================Zerando os vetores=====================================


phase_field_old= +0.d0
phase_field_new= +0.d0

TNEW     = T0
TOld     = TNEW

conc_soluto_new = C0
conc_soluto_old = C0

!=============================NUCLEO e CONCENTRAÇÃO INICIAL==========================
phase_field_old(1:NX,1:4)=+1.d0
conc_soluto_old(1:NX,1:4)=Ke*C0

! casoT: segundo soluto e rascunhos da particao KKS (como o tipo_inicial 3 do 3D:
! frente plana nas 4 primeiras camadas, solido com k(x0)*x0, liquido com x0)
if (ternario == 1) then
  allocate(conc2_old(1:Nx,1:Ny), conc2_new(1:Nx,1:Ny), tmp_cl(1:Nx,1:Ny), tmp_cs(1:Nx,1:Ny))
  conc2_old = x0_2 ; conc2_new = x0_2
  conc2_old(1:NX,1:4) = k_ter(x0_2,2)*x0_2
  conc_soluto_new = x0_1
  conc_soluto_old = x0_1
  conc_soluto_old(1:NX,1:4) = k_ter(x0_1,1)*x0_1
  tmp_cl = 0.d0 ; tmp_cs = 0.d0
  write(*,"('casoT: ternario, G = ',ES10.3,' K/m, taxa = ',F8.3,' K/s, h quintico = ',I0)") G_z, taxa_resfr, h_quintico
  ! escoamento_ter: eutetico (psi so ocupa memoria com eutetico = 1)
  if (eutetico == 1) then
    allocate(psi_old(1:Nx,1:Ny), psi_new(1:Nx,1:Ny))
    psi_old = 0.d0 ; psi_new = 0.d0
    call ler_eutetico
    ! frente de Sun e Beckermann: perfil de largura dx; Gam so mantem o perfil; Vmax = 0,25 dx/dt
    del_eut  = dx
    Gam_eut  = 0.1d0*dx*dx/DELTA_T
    Vmax_eut = 0.25d0*dx/DELTA_T
    write(*,"('Eutetico: V(1 K) = ',ES10.3,' m/s, V maxima = ',ES10.3,' m/s (dT = ',F6.2,' K)')") &
          mu_eut, Vmax_eut, sqrt(Vmax_eut/mu_eut)
  else
    allocate(psi_old(1,1), psi_new(1,1))
    eutetico = 0
  end if
  if (reinicio == 1) call ler_restart2d
end if
if (ternario /= 1 .and. eutetico == 1) stop 'escoamento_ter: o eutetico exige ternario = 1'

!phase_field_old(0.80*nx,0.80*ny)=+1.d0
!conc_soluto_old(0.80*nx,0.80*ny)=Ke*C0


!phase_field_old(0.40*nx,0.40*ny)=+1.d0
!conc_soluto_old(0.40*nx,0.40*ny)=Ke*C0


TX = 10
!==================================================================================


!==================================================================================


end subroutine entrada

