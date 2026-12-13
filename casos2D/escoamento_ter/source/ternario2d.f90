! ============================================================================
! ternario2d.f90 -- casoT: liga ternaria nao diluida no codigo 2D, transcrita do
! codigo 3D (source/ternario.f90, ter_part.inc, ter_body.inc), sem a dimensao z:
!   fase    dphi/dt = M [ ... - w g' + h' dS_v (T_L(cl_1,cl_2) - T) ]   (equacao_campo_fase)
!   soluto  dc_i/dt = div[ D_l,i (1-h) grad cl_i + D_s,i h grad cs_i ],  i = 1,2
!   KKS     c_i = cl_i [1 + (k_i(cl_i)-1) h],  cs_i = k_i(cl_i) cl_i
! ============================================================================

subroutine ler_ternario
use variaveis
implicit none
integer :: iu, m, ios_m
double precision :: M1l, M2l
open(newunit=iu, file='ternario.dat', status='old', action='read')
read(iu,*)
read(iu,*) x0_1, x0_2
read(iu,*) Dliq_1, Dliq_2
read(iu,*) Dsol_1, Dsol_2
read(iu,*) dS_v
read(iu,*) Tshift
read(iu,*) nT1 ; read(iu,*) (xT1(m), m=1,nT1) ; read(iu,*) (yT1(m), m=1,nT1)
read(iu,*) nT2 ; read(iu,*) (xT2(m), m=1,nT2) ; read(iu,*) (yT2(m), m=1,nT2)
read(iu,*) nk1 ; read(iu,*) (xk1(m), m=1,nk1) ; read(iu,*) (yk1(m), m=1,nk1)
read(iu,*) nk2 ; read(iu,*) (xk2(m), m=1,nk2) ; read(iu,*) (yk2(m), m=1,nk2)
read(iu,*,iostat=ios_m) M1l, M2l          ! escoamento_ter: linha opcional com as massas molares
if (ios_m == 0) then
  M_1 = M1l ; M_2 = M2l
end if
close(iu)
if (max(nT1,nT2,nk1,nk2) > NTAB) stop 'ternario.dat: tabela maior que NTAB'
C0    = x0_1
Ke    = real(k_ter(x0_1, 1))
D_liq = max(Dliq_1, Dliq_2)
D_sol = max(Dsol_1, Dsol_2)
write(*,"(/,'### Liga ternaria nao diluida (ternario.dat) ###')")
write(*,"('x0 soluto 1 = ',F10.6,'   x0 soluto 2 = ',F10.6,' (fracao molar)')") x0_1, x0_2
write(*,"('k1(x0) = ',F8.4,'   k2(x0) = ',F8.4)") k_ter(x0_1,1), k_ter(x0_2,2)
write(*,"('T_L(x0) = ',F10.3,' K   dS_v = ',ES12.4,' J/m3K')") T_liq(x0_1,x0_2), dS_v
write(*,"('D_liq = ',2ES11.3,'   D_sol = ',2ES11.3,' m2/s')") Dliq_1, Dliq_2, Dsol_1, Dsol_2
write(*,"('massas molares dos solutos: ',2F10.4,' g/mol',/)") M_1, M_2
end subroutine ler_ternario


! Mobilidade de interface fina para varios solutos (igual a auxiliar_ternario do 3D).
subroutine auxiliar_ternario
use variaveis
implicit none
double precision :: k1, k2, m1, m2, z1, z2, inv_m
double precision, parameter :: dxm = 1.d-4
k1 = k_ter(x0_1, 1)
k2 = k_ter(x0_2, 2)
m1 = (T_liq(x0_1+dxm, x0_2) - T_liq(x0_1-dxm, x0_2))/(2.d0*dxm)
m2 = (T_liq(x0_1, x0_2+dxm) - T_liq(x0_1, x0_2-dxm))/(2.d0*dxm)
z1 = dS_v*m1*(k1-1.d0)*x0_1*integral_k(k1)
z2 = dS_v*m2*(k2-1.d0)*x0_2*integral_k(k2)
inv_m = (E0*E0/Sigma)*( Beta*dS_v + (E0/sqrt(2.d0*W0))*(z1/Dliq_1 + z2/Dliq_2) )
M0 = ajuste/inv_m
write(*,"('Ternario: m1 = ',F9.2,' K  m2 = ',F9.2,' K  zeta1 = ',ES11.3,'  zeta2 = ',ES11.3,'  M0 = ',ES12.4)") &
      m1, m2, z1, z2, M0
contains
  double precision function integral_k(kk)
  double precision, intent(in) :: kk
  double precision :: p, hp
  integer :: nn
  integer, parameter :: NP = 2000
  integral_k = 0.d0
  do nn = 1, NP
    p = (dble(nn)-0.5d0)/dble(NP)
    hp = h_de(p)
    integral_k = integral_k + hp*(1.d0-hp)/(((1.d0-hp)+hp*kk)*p*(1.d0-p))/dble(NP)
  end do
  end function integral_k
end subroutine auxiliar_ternario


! Difusao dos dois solutos. Soluto 1 em conc_soluto_old/new (o principal faz old <= new
! no fim do passo, como no binario); soluto 2 em conc2_old/new, trocado aqui.
subroutine concentracao_ternario
use variaveis
implicit none
InvDX = 1.d0/(dx*dx) ; InvDY = 1.d0/(dy*dy)
call difusao_comp(conc_soluto_old, conc_soluto_new, 1, Dliq_1, Dsol_1)
call difusao_comp(conc2_old,       conc2_new,       2, Dliq_2, Dsol_2)
conc2_old = conc2_new
end subroutine concentracao_ternario


subroutine difusao_comp(co, cn, comp, Dl, Ds)
use variaveis
use escoamento, only: qx, qy
implicit none
double precision, intent(inout) :: co(Nx,Ny), cn(Nx,Ny)
integer, intent(in) :: comp
double precision, intent(in) :: Dl, Ds
double precision :: hP, hE, hW, hN, hS, lP, lE, lW, lN, lS, sP, sE, sW, sN, sS
double precision :: fe, fw, fn, fs, hf, adv, DlE, DlW, DlN, DlS

! particao KKS de cada celula (uma vez por celula)
!$omp parallel do default(shared) private(i,j,hP) schedule(dynamic,4)
do j = 1, ny
  do i = 1, nx
    cn(i,j) = co(i,j)
    hP = h_de(phase_field_old(i,j))
    tmp_cl(i,j) = cl_ter(co(i,j), hP, comp)
    tmp_cs(i,j) = k_ter(tmp_cl(i,j), comp)*tmp_cl(i,j)
  end do
end do
!$omp end parallel do

!$omp parallel do default(shared) schedule(dynamic,4) &
!$omp private(i,j,hP,hE,hW,hN,hS,lP,lE,lW,lN,lS,sP,sE,sW,sN,sS,fe,fw,fn,fs,hf,adv,DlE,DlW,DlN,DlS)
do j = 2, ny-1
  do i = 2, nx-1
    hP = h_de(phase_field_old(i,j))
    hE = h_de(phase_field_old(i+1,j)) ; hW = h_de(phase_field_old(i-1,j))
    hN = h_de(phase_field_old(i,j+1)) ; hS = h_de(phase_field_old(i,j-1))
    lP = tmp_cl(i,j)   ; sP = tmp_cs(i,j)
    lE = tmp_cl(i+1,j) ; sE = tmp_cs(i+1,j)
    lW = tmp_cl(i-1,j) ; sW = tmp_cs(i-1,j)
    lN = tmp_cl(i,j+1) ; sN = tmp_cs(i,j+1)
    lS = tmp_cl(i,j-1) ; sS = tmp_cs(i,j-1)
    if (eutetico == 1) then
      ! escoamento_ter: no eutetico (fracao psi do liquido local) a difusividade e a do solido
      DlE = Dl + (Ds-Dl)*0.5d0*(psi_old(i,j)+psi_old(i+1,j)) ; DlW = Dl + (Ds-Dl)*0.5d0*(psi_old(i,j)+psi_old(i-1,j))
      DlN = Dl + (Ds-Dl)*0.5d0*(psi_old(i,j)+psi_old(i,j+1)) ; DlS = Dl + (Ds-Dl)*0.5d0*(psi_old(i,j)+psi_old(i,j-1))
    else
      DlE = Dl ; DlW = Dl ; DlN = Dl ; DlS = Dl
    end if
    hf = 0.5d0*(hP+hE) ; fe = DlE*(1.d0-hf)*(lE-lP) + Ds*hf*(sE-sP)
    hf = 0.5d0*(hP+hW) ; fw = DlW*(1.d0-hf)*(lP-lW) + Ds*hf*(sP-sW)
    hf = 0.5d0*(hP+hN) ; fn = DlN*(1.d0-hf)*(lN-lP) + Ds*hf*(sN-sP)
    hf = 0.5d0*(hP+hS) ; fs = DlS*(1.d0-hf)*(lP-lS) + Ds*hf*(sP-sS)
    ! fluxo exatamente zero nas paredes (como no 3D)
    if (i == 2)    fw = 0.d0
    if (i == nx-1) fe = 0.d0
    if (j == 2)    fs = 0.d0
    if (j == ny-1) fn = 0.d0
    ! escoamento_ter: advecao conservativa div(q cl) (como no escoamento_bin), faces com media centrada.
    ! Celula (i,j) da fase = celula (i-1,j-1) do escoamento; nas paredes q = 0 (fluxo zero exato).
    adv = 0.d0
    if (esc_liga == 1) adv = ( qx(i-1,j-1)*0.5d0*(lP+lE) - qx(i-2,j-1)*0.5d0*(lW+lP) )/dx &
                           + ( qy(i-1,j-1)*0.5d0*(lP+lN) - qy(i-1,j-2)*0.5d0*(lS+lP) )/dy
    cn(i,j) = co(i,j) + DELTA_T*( InvDX*(fe-fw) + InvDY*(fn-fs) - adv )
  end do
end do
!$omp end parallel do

co = cn
cn(1:NX,1)  = co(1:NX,2)
cn(1:NX,ny) = co(1:NX,ny-1)
cn(1,1:NY)  = co(2,1:NY)
cn(nx,1:NY) = co(nx-1,1:NY)
end subroutine difusao_comp


! Reinicio com referencial movel (igual a ler_restart do 3D, sem a dimensao z):
! a linha jj do arquivo vai para jj-j_desl; as j_desl linhas do topo recebem liquido
! (phi = 0) com a concentracao da ultima linha do arquivo. O deslocamento de T0
! (T0 = T0_ant - taxa*t + G*j_desl*dy) e feito pelo script da cadeia.
subroutine ler_restart2d
use variaveis
implicit none
integer :: iu_r, ios_r, ii, jj, jn, ncol
double precision :: xr, yr, phir, tr, cr, cr2, vals(12), psir
character(len=512) :: cab
logical :: tem_psi
if (j_desl < 0 .or. j_desl >= Ny) stop 'reinicio: deslocamento invalido'
open(newunit=iu_r, file='restart.dat', status='old', action='read', iostat=ios_r)
if (ios_r /= 0) stop 'reinicio: restart.dat nao encontrado'
tem_psi = .false. ; ncol = 6
do ii = 1, 4
  read(iu_r,'(A)') cab
  if (index(cab,'variables') > 0) then
    ncol = count_aspas(cab)/2                 ! escoamento_ter: colunas pelo cabecalho
    tem_psi = index(cab,'Eutetico') > 0
  end if
end do
psir = 0.d0
do jj = 1, Ny
  do ii = 1, Nx
    read(iu_r,*,iostat=ios_r) vals(1:ncol)
    if (ios_r /= 0) stop 'reinicio: restart.dat menor que a malha'
    xr = vals(1) ; yr = vals(2) ; phir = vals(3) ; tr = vals(4) ; cr = vals(5) ; cr2 = vals(6)
    if (tem_psi) psir = vals(ncol)
    jn = jj - j_desl
    if (jn >= 1) then
      phase_field_old(ii,jn) = phir ; phase_field_new(ii,jn) = phir
      conc_soluto_old(ii,jn) = cr   ; conc_soluto_new(ii,jn) = cr
      conc2_old(ii,jn) = cr2        ; conc2_new(ii,jn) = cr2
      if (eutetico == 1) psi_old(ii,jn) = psir
    end if
    if (jj == Ny .and. j_desl > 0) then
      phase_field_old(ii,Ny-j_desl+1:Ny) = 0.d0 ; phase_field_new(ii,Ny-j_desl+1:Ny) = 0.d0
      conc_soluto_old(ii,Ny-j_desl+1:Ny) = cr   ; conc_soluto_new(ii,Ny-j_desl+1:Ny) = cr
      conc2_old(ii,Ny-j_desl+1:Ny) = cr2        ; conc2_new(ii,Ny-j_desl+1:Ny) = cr2
      if (eutetico == 1) psi_old(ii,Ny-j_desl+1:Ny) = 0.d0
    end if
  end do
end do
close(iu_r)
if (eutetico == 1) psi_new = psi_old
write(*,"('reinicio: ',I0,' colunas, eutetico no arquivo: ',L1)") ncol, tem_psi
write(*,"('casoT: restart.dat lido (',I0,' x ',I0,'), deslocamento = ',I0,' linhas')") Nx, Ny, j_desl
contains
  integer function count_aspas(s)
  character(len=*), intent(in) :: s
  integer :: m
  count_aspas = 0
  do m = 1, len_trim(s)
    if (s(m:m) == '"') count_aspas = count_aspas + 1
  end do
  end function count_aspas
end subroutine ler_restart2d
