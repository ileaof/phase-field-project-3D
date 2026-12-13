module conc_mod
! versao paralela (etapa B): como a etapa A (G0, mu e medias harmonicas nas faces calculadas
! uma vez por passo), com OpenMP. O numero aleatorio sorteado e nao usado do original foi retirado.
implicit none
double precision, allocatable :: G0(:,:), MU(:,:), HXf(:,:), HYf(:,:)
end module conc_mod

subroutine concentracao_soluto
use variaveis, only: nx, ny, dx, dy, DELTA_T, Ke, D_liq, D_sol, phase_field_old, conc_soluto_old, conc_soluto_new
use conc_mod
implicit none
integer :: i, j
double precision :: hh, cl, cs, dtx, dty, Dc, P

if (.not. allocated(G0)) allocate(G0(nx,ny), MU(nx,ny), HXf(nx,ny), HYf(nx,ny))
dtx = DELTA_T/(dx*dx); dty = DELTA_T/(dy*dy)

!$omp parallel private(i, j, hh, cl, cs, Dc, P)
!$omp do schedule(dynamic,8)
do j = 1, ny
  do i = 1, nx
    P = phase_field_old(i,j)
    hh = P*P*P*(10.d0-15.d0*P+6.d0*P*P)   ! source_fis: h quintico (igual a fase)
    cl = conc_soluto_old(i,j)/(Ke*hh + (1.d0-hh))
    cs = Ke*cl
    G0(i,j) = (1.d0-hh)*cl*(1.d0-cl) + hh*cs*(1.d0-cs)
    MU(i,j) = log(cl/(1.d0-cl))
  end do
end do
!$omp end do
!$omp do schedule(dynamic,8)
do j = 1, ny
  do i = 1, nx-1
    HXf(i,j) = 2.d0/(1.d0/G0(i,j) + 1.d0/G0(i+1,j))
  end do
  if (j < ny) then
    do i = 1, nx
      HYf(i,j) = 2.d0/(1.d0/G0(i,j) + 1.d0/G0(i,j+1))
    end do
  end if
end do
!$omp end do
!$omp do schedule(dynamic,8)
do j = 2, ny-1
  do i = 2, nx-1
    if (phase_field_old(i,j) <= 0.95d0) then
      Dc = D_liq
    else
      Dc = D_sol
    end if
    conc_soluto_new(i,j) = conc_soluto_old(i,j) + Dc*( &
        dtx*( HXf(i,j)*(MU(i+1,j)-MU(i,j)) - HXf(i-1,j)*(MU(i,j)-MU(i-1,j)) ) + &
        dty*( HYf(i,j)*(MU(i,j+1)-MU(i,j)) - HYf(i,j-1)*(MU(i,j)-MU(i,j-1)) ) )
  end do
  conc_soluto_new(1,j) = conc_soluto_old(1,j); conc_soluto_new(nx,j) = conc_soluto_old(nx,j)
end do
!$omp end do
!$omp do schedule(dynamic,8)
do j = 1, ny
  if (j == 1 .or. j == ny) conc_soluto_new(:,j) = conc_soluto_old(:,j)
  conc_soluto_old(:,j) = conc_soluto_new(:,j)
end do
!$omp end do
!$omp end parallel

!=========  Decoracao do contorno (igual ao original) ==============================
conc_soluto_new(1:NX,1)  = conc_soluto_old(1:NX,2)
conc_soluto_new(1:NX,ny) = conc_soluto_old(1:NX,ny-1)
conc_soluto_new(1,1:NY)  = conc_soluto_old(2,1:NY)
conc_soluto_new(nx,1:NY) = conc_soluto_old(nx-1,1:NY)
end subroutine concentracao_soluto
