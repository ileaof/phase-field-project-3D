module conc_mod
! source_gpu: mesmo soluto do source_fis (G0, mu e medias harmonicas nas faces), lacos em OpenMP target.
! G0, MU, HXf, HYf sao alocados e mapeados na GPU em principal (aloca_conc).
implicit none
double precision, allocatable :: G0(:,:), MU(:,:), HXf(:,:), HYf(:,:)
double precision, allocatable :: CLa(:,:)   ! source_esc: composicao do liquido (KKS), para a advecao e o empuxo
end module conc_mod

subroutine concentracao_soluto
use variaveis, only: nx, ny, dx, dy, DELTA_T, Ke, D_liq, D_sol, phase_field_old, conc_soluto_old, conc_soluto_new, esc_liga
use conc_mod
use escoamento, only: qx, qy
use graos, only: livre
implicit none
integer :: i, j, nnx, nny, liga
double precision :: hh, cl, cs, dtx, dty, Dc, P, Kel, Dl, Ds, adv, dtl, rdx, rdy, mE, mW, mN, mS

nnx = nx; nny = ny; Kel = Ke; Dl = D_liq; Ds = D_sol; liga = esc_liga; dtl = DELTA_T; rdx = 1.d0/dx; rdy = 1.d0/dy
dtx = DELTA_T/(dx*dx); dty = DELTA_T/(dy*dy)

!$omp target teams distribute parallel do collapse(2) private(hh, cl, cs, P)
do j = 1, nny
  do i = 1, nnx
    P = phase_field_old(i,j)
    hh = P*P*P*(10.d0-15.d0*P+6.d0*P*P)   ! h quintico (igual a fase)
    cl = conc_soluto_old(i,j)/(Kel*hh + (1.d0-hh))
    cs = Kel*cl
    G0(i,j) = (1.d0-hh)*cl*(1.d0-cl) + hh*cs*(1.d0-cs)
    MU(i,j) = log(cl/(1.d0-cl))
    CLa(i,j) = cl
  end do
end do
!$omp target teams distribute parallel do collapse(2)
do j = 1, nny
  do i = 1, nnx
    ! media harmonica 2ab/(a+b): 1 divisao em vez de 3 (igual a menos de arredondamento)
    if (i < nnx) HXf(i,j) = 2.d0*G0(i,j)*G0(i+1,j)/(G0(i,j) + G0(i+1,j))
    if (j < nny) HYf(i,j) = 2.d0*G0(i,j)*G0(i,j+1)/(G0(i,j) + G0(i,j+1))
  end do
end do
!$omp target teams distribute parallel do collapse(2) private(Dc, adv, mE, mW, mN, mS)
do j = 2, nny-1
  do i = 2, nnx-1
    if (phase_field_old(i,j) <= 0.95d0) then
      Dc = Dl
    else
      Dc = Ds
    end if
    ! source_esc: advecao conservativa div(q c_l), faces com media centrada (Pe de celula ~ 0,05).
    ! Celula (i,j) do campo de fase = celula (i-1,j-1) do escoamento; face E = qx(i-1,j-1), W = qx(i-2,j-1),
    ! N = qy(i-1,j-1), S = qy(i-1,j-2); nas bordas (i = 2, nx-1; j = 2, ny-1) as faces sao paredes (q = 0).
    ! source_flu: face que toca celula de grao livre -> sem advecao (o grao e transladado inteiro)
    adv = 0.d0
    if (liga == 1) then
      mE = 1.d0 - max(livre(i,j), livre(i+1,j)); mW = 1.d0 - max(livre(i,j), livre(i-1,j))
      mN = 1.d0 - max(livre(i,j), livre(i,j+1)); mS = 1.d0 - max(livre(i,j), livre(i,j-1))
      adv = rdx*( mE*qx(i-1,j-1)*0.5d0*(CLa(i,j)+CLa(i+1,j)) - mW*qx(i-2,j-1)*0.5d0*(CLa(i-1,j)+CLa(i,j)) ) &
          + rdy*( mN*qy(i-1,j-1)*0.5d0*(CLa(i,j)+CLa(i,j+1)) - mS*qy(i-1,j-2)*0.5d0*(CLa(i,j-1)+CLa(i,j)) )
    end if
    conc_soluto_new(i,j) = conc_soluto_old(i,j) + Dc*( &
        dtx*( HXf(i,j)*(MU(i+1,j)-MU(i,j)) - HXf(i-1,j)*(MU(i,j)-MU(i-1,j)) ) + &
        dty*( HYf(i,j)*(MU(i,j+1)-MU(i,j)) - HYf(i,j-1)*(MU(i,j)-MU(i,j-1)) ) ) - dtl*adv
  end do
end do
! bordas mantem o valor velho; depois old = new (como no source_fis)
!$omp target teams distribute parallel do collapse(2)
do j = 1, nny
  do i = 1, nnx
    if (i == 1 .or. i == nnx .or. j == 1 .or. j == nny) conc_soluto_new(i,j) = conc_soluto_old(i,j)
    conc_soluto_old(i,j) = conc_soluto_new(i,j)
  end do
end do

!=========  Decoracao do contorno (igual ao original) ==============================
!$omp target teams distribute parallel do
do i = 1, nnx
  conc_soluto_new(i,1)   = conc_soluto_old(i,2)
  conc_soluto_new(i,nny) = conc_soluto_old(i,nny-1)
end do
!$omp target teams distribute parallel do
do j = 1, nny
  conc_soluto_new(1,j)   = conc_soluto_old(2,j)
  conc_soluto_new(nnx,j) = conc_soluto_old(nnx-1,j)
end do
end subroutine concentracao_soluto
