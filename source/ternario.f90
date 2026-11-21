! ============================================================================
! ternario.f90 -- ligas ternarias nao diluidas (Al-Cu-Nb e semelhantes)
! ----------------------------------------------------------------------------
! Ativado por entrada.dat linha 44 (ternario = 1). Dados em ternario.dat, gerado
! a partir do CALPHAD por ternario/prep_AlCuNb.py. Modelo:
!   fase    dphi/dt = M [div(eps^2 grad phi) + A - w g' + h' dS_v (T_L(cl_1,cl_2) - T)]
!   soluto  dc_i/dt = div[ D_l,i (1-h) grad cl_i + D_s,i h grad cs_i ],  i = 1,2
!   KKS     c_i = cl_i [1 + (k_i(cl_i)-1) h],  cs_i = k_i(cl_i) cl_i
! T_L e k_i vem de tabelas CALPHAD (fracao molar), validas para liquidos
! concentrados (ate ~34 %p Cu): nao ha linearizacao diluida em c, apenas em T
! em torno da liquidus local (Eiken, Boettger, Steinbach, PRE 73 (2006) 066122).
! ============================================================================

subroutine ler_ternario
use variaveis
implicit none
integer :: iu, m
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
close(iu)
if (max(nT1,nT2,nk1,nk2) > NTAB) stop 'ternario.dat: tabela maior que NTAB'

! O binario usa C0, Ke e D_liq; no ternario eles passam a ser os do soluto 1 (Cu),
! para a condicao inicial e o passo de tempo (D_liq = maior difusividade do liquido).
C0    = x0_1
Ke    = real(k_ter(x0_1, 1))
D_liq = max(Dliq_1, Dliq_2)
D_sol = max(Dsol_1, Dsol_2)

write(*,"(/,'### Liga ternaria nao diluida (ternario.dat) ###')")
write(*,"('x0 soluto 1 = ',F10.6,'   x0 soluto 2 = ',F10.6,' (fracao molar)')") x0_1, x0_2
write(*,"('k1(x0) = ',F8.4,'   k2(x0) = ',F8.4)") k_ter(x0_1,1), k_ter(x0_2,2)
write(*,"('T_L(x0) = ',F10.3,' K   dS_v = ',ES12.4,' J/m3K')") T_liq(x0_1,x0_2), dS_v
write(*,"('D_liq = ',2ES11.3,'   D_sol = ',2ES11.3,' m2/s',/)") Dliq_1, Dliq_2, Dsol_1, Dsol_2
end subroutine ler_ternario


! Mobilidade de interface fina (Kim, Kim e Suzuki 1999) estendida a varios solutos:
!   1/M = (eps^2/sigma) [ beta dS_v + eps/(D... sqrt(2w)) sum_i zeta_i/D_l,i ],
!   zeta_i = dS_v m_i (k_i - 1) cl_i^e  int_0^1 h(1-h) / {[(1-h) + h k_i] phi(1-phi)} dphi,
! que recai na expressao binaria de auxiliar.f90 no limite diluido de van 't Hoff
! (dS_v m (k-1) = R T (1-k)^2 / Vm). Avaliada na composicao da liga.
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
  integer :: n
  integer, parameter :: NP = 2000
  integral_k = 0.d0
  do n = 1, NP
    p = (dble(n)-0.5d0)/dble(NP)
    if (h_quintico == 1) then
      hp = p**3*(10.d0-15.d0*p+6.d0*p*p)
    else
      hp = p*p*(3.d0-2.d0*p)
    end if
    integral_k = integral_k + hp*(1.d0-hp)/(((1.d0-hp)+hp*kk)*p*(1.d0-p))/dble(NP)
  end do
  end function integral_k
end subroutine auxiliar_ternario


! Difusao dos dois solutos. O soluto 1 usa conc_soluto_old/new (como no binario:
! o principal faz old <= new no fim do passo); o soluto 2 usa conc2_old/new e e
! trocado aqui mesmo.
subroutine concentracao_ternario
use variaveis
implicit none
InvDX = 1.d0/(dx*dx) ; InvDY = 1.d0/(dy*dy) ; InvDZ = 1.d0/(dz*dz)
call difusao_comp(conc_soluto_old, conc_soluto_new, 1, Dliq_1, Dsol_1)
call difusao_comp(conc2_old,       conc2_new,       2, Dliq_2, Dsol_2)
if (use_gpu) then
  !$omp target teams distribute parallel do collapse(3) private(i,j,k)
  do k=1,nz
    do j=1,ny
      do i=1,nx
        conc2_old(i,j,k) = conc2_new(i,j,k)
      end do
    end do
  end do
  !$omp end target teams distribute parallel do
else
  !$omp parallel do collapse(2) default(none) shared(conc2_old,conc2_new,nx,ny,nz) private(i,j,k)
  do k=1,nz
    do j=1,ny
      do i=1,nx
        conc2_old(i,j,k) = conc2_new(i,j,k)
      end do
    end do
  end do
  !$omp end parallel do
end if
end subroutine concentracao_ternario


subroutine difusao_comp(co, cn, comp, Dl, Ds)
use variaveis
implicit none
double precision, intent(inout) :: co(Nx,Ny,Nz), cn(Nx,Ny,Nz)
integer, intent(in) :: comp
double precision, intent(in) :: Dl, Ds
double precision :: hP, hE, hW, hN, hS, hT, hB
double precision :: lP, lE, lW, lN, lS, lT, lB
double precision :: sP, sE, sW, sN, sS, sT, sB
double precision :: fe, fw, fn, fs, ft, fb, hf

if (use_gpu) then

  ! Passo 1: copia e particao KKS de cada celula (cl, cs guardados em tmp_cl, tmp_cs),
  ! uma vez por celula em vez de sete vezes no estencil.
  !$omp target teams distribute parallel do collapse(3) private(i,j,k,PP,hP)
  do k=1,nz
    do j=1,ny
      do i=1,nx
        include 'ter_part.inc'
      end do
    end do
  end do
  !$omp end target teams distribute parallel do

  !$omp target teams distribute parallel do collapse(3) &
  !$omp private(i,j,k,PP,PN,PS,PW,PE,PT,PB) &
  !$omp private(hP,hE,hW,hN,hS,hT,hB) &
  !$omp private(lP,lE,lW,lN,lS,lT,lB,sP,sE,sW,sN,sS,sT,sB) &
  !$omp private(fe,fw,fn,fs,ft,fb,hf)
  do k=2,nz-1
    do j=2,ny-1
      do i=2,nx-1
        include 'ter_body.inc'
      end do
    end do
  end do
  !$omp end target teams distribute parallel do

  !$omp target teams distribute parallel do collapse(3) private(i,j,k)
  do k=1,nz
    do j=1,ny
      do i=1,nx
        co(i,j,k) = cn(i,j,k)
      end do
    end do
  end do
  !$omp end target teams distribute parallel do

  !$omp target
  if (periodico == 1) then
  ! mesmo periodo da fase (interior 3..n-2): as celulas 2 e n-1 viram fantasmas. O fluxo
  ! entre n-2 e n-1 e o mesmo que entre 2 e 3 (mesmo phi e cl), logo conserva o soluto.
  cn(1:NX,1,1:NZ)    = co(1:NX,ny-3,1:NZ)
  cn(1:NX,2,1:NZ)    = co(1:NX,ny-2,1:NZ)
  cn(1:NX,ny-1,1:NZ) = co(1:NX,3,1:NZ)
  cn(1:NX,ny,1:NZ)   = co(1:NX,4,1:NZ)
  cn(1,1:NY,1:NZ)    = cn(nx-3,1:NY,1:NZ)
  cn(2,1:NY,1:NZ)    = cn(nx-2,1:NY,1:NZ)
  cn(nx-1,1:NY,1:NZ) = cn(3,1:NY,1:NZ)
  cn(nx,1:NY,1:NZ)   = cn(4,1:NY,1:NZ)
  else
  cn(1:NX,1,1:NZ)  = co(1:NX,2,1:NZ)
  cn(1:NX,ny,1:NZ) = co(1:NX,ny-1,1:NZ)
  cn(1,1:NY,1:NZ)  = co(2,1:NY,1:NZ)
  cn(nx,1:NY,1:NZ) = co(nx-1,1:NY,1:NZ)
  end if
  cn(1:NX,1:NY,1)  = co(1:NX,1:NY,2)
  cn(1:NX,1:NY,nz) = co(1:NX,1:NY,nz-1)
  if (periodico == 1) then
    cn(1:NX,1:NY,1)  = cn(1:NX,1:NY,2)
    cn(1:NX,1:NY,nz) = cn(1:NX,1:NY,nz-1)
  end if
  !$omp end target

else

  !$omp parallel do collapse(2) schedule(static) default(none) &
  !$omp shared(co,cn,comp,phase_field_old,tmp_cl,tmp_cs,nx,ny,nz,h_quintico) private(i,j,k,PP,hP)
  do k=1,nz
    do j=1,ny
      do i=1,nx
        include 'ter_part.inc'
      end do
    end do
  end do
  !$omp end parallel do
  !$omp parallel do collapse(2) schedule(static) default(none) &
  !$omp shared(co,cn,comp,Dl,Ds,phase_field_old,tmp_cl,tmp_cs,nx,ny,nz,DELTA_T,InvDX,InvDY,InvDZ,h_quintico) &
  !$omp private(i,j,k,PP,PN,PS,PW,PE,PT,PB) &
  !$omp private(hP,hE,hW,hN,hS,hT,hB) &
  !$omp private(lP,lE,lW,lN,lS,lT,lB,sP,sE,sW,sN,sS,sT,sB) &
  !$omp private(fe,fw,fn,fs,ft,fb,hf)
  do k=2,nz-1
    do j=2,ny-1
      do i=2,nx-1
        include 'ter_body.inc'
      end do
    end do
  end do
  !$omp end parallel do
  co = cn
  if (periodico == 1) then
  cn(1:NX,1,1:NZ)    = co(1:NX,ny-3,1:NZ)
  cn(1:NX,2,1:NZ)    = co(1:NX,ny-2,1:NZ)
  cn(1:NX,ny-1,1:NZ) = co(1:NX,3,1:NZ)
  cn(1:NX,ny,1:NZ)   = co(1:NX,4,1:NZ)
  cn(1,1:NY,1:NZ)    = cn(nx-3,1:NY,1:NZ)
  cn(2,1:NY,1:NZ)    = cn(nx-2,1:NY,1:NZ)
  cn(nx-1,1:NY,1:NZ) = cn(3,1:NY,1:NZ)
  cn(nx,1:NY,1:NZ)   = cn(4,1:NY,1:NZ)
  else
  cn(1:NX,1,1:NZ)  = co(1:NX,2,1:NZ)
  cn(1:NX,ny,1:NZ) = co(1:NX,ny-1,1:NZ)
  cn(1,1:NY,1:NZ)  = co(2,1:NY,1:NZ)
  cn(nx,1:NY,1:NZ) = co(nx-1,1:NY,1:NZ)
  end if
  cn(1:NX,1:NY,1)  = co(1:NX,1:NY,2)
  cn(1:NX,1:NY,nz) = co(1:NX,1:NY,nz-1)
  if (periodico == 1) then
    cn(1:NX,1:NY,1)  = cn(1:NX,1:NY,2)
    cn(1:NX,1:NY,nz) = cn(1:NX,1:NY,nz-1)
  end if

end if
end subroutine difusao_comp
