module conc_mod
! versao rapida (etapa A): grandezas por celula calculadas uma vez por passo
!   G0 = (1-h) CL (1-CL) + h CS (1-CS)   (mobilidade sem o D)
!   mu = log(CL/(1-CL))                  (potencial)
! e medias harmonicas nas faces calculadas uma vez (cada face e compartilhada por 2 celulas).
! Como no original, D (liquido ou solido) vem do phi da celula central e multiplica as quatro faces:
!   2/(1/(D a) + 1/(D b)) = D * 2/(1/a + 1/b)
implicit none
double precision, allocatable :: G0(:,:), MU(:,:), HXf(:,:), HYf(:,:)
end module conc_mod

subroutine concentracao_soluto
use variaveis
use conc_mod
implicit none
double precision :: hh, cl, cs, dtx, dty

if (.not. allocated(G0)) allocate(G0(nx,ny), MU(nx,ny), HXf(nx,ny), HYf(nx,ny))

InvDX = 1.D0/(DX*DX)
InvDY = 1.D0/(DY*DY)
dtx = DELTA_T*InvDX; dty = DELTA_T*InvDY

conc_soluto_new = conc_soluto_old

do j = 1, ny
  do i = 1, nx
    PP = phase_field_old(i,j)
    hh = PP*PP*(3.d0-2.D0*PP)
    cl = conc_soluto_old(i,j)/(Ke*hh + (1.d0-hh))
    cs = Ke*cl
    G0(i,j) = (1.d0-hh)*cl*(1.d0-cl) + hh*cs*(1.d0-cs)
    MU(i,j) = log(cl/(1.d0-cl))
  end do
end do
! HXf(i,j): face entre (i,j) e (i+1,j);  HYf(i,j): face entre (i,j) e (i,j+1)
do j = 1, ny
  do i = 1, nx-1
    HXf(i,j) = 2.d0/(1.d0/G0(i,j) + 1.d0/G0(i+1,j))
  end do
end do
do j = 1, ny-1
  do i = 1, nx
    HYf(i,j) = 2.d0/(1.d0/G0(i,j) + 1.d0/G0(i,j+1))
  end do
end do

do J = 2, ny-1
  do I = 2, nx-1
    PP = phase_field_old(i,j)
    If (PP <= 0.95d0) then
      D_soluto_C = D_liq
    Else
      D_soluto_C = D_sol
    End if
    ! numero aleatorio sorteado e nao usado, como no original (mantem a sequencia do gerador
    ! igual a da referencia; pode sair quando nao for mais preciso comparar bit a bit)
    call random_number(ran)
    conc_soluto_new(i,j) = conc_soluto_old(i,j) + D_soluto_C*( &
        dtx*( HXf(i,j)*(MU(i+1,j)-MU(i,j)) - HXf(i-1,j)*(MU(i,j)-MU(i-1,j)) ) + &
        dty*( HYf(i,j)*(MU(i,j+1)-MU(i,j)) - HYf(i,j-1)*(MU(i,j)-MU(i,j-1)) ) )
  end do
end do

conc_soluto_old = conc_soluto_new

!=========  Decoracao do contorno (igual ao original) ==============================
conc_Soluto_new(1:NX,1)  = Conc_Soluto_Old(1:NX,2)
conc_Soluto_new(1:NX,ny) = Conc_Soluto_Old(1:NX,ny-1)
Conc_Soluto_new(1,1:NY)  = Conc_Soluto_Old(2,1:NY)
Conc_Soluto_new(nx,1:NY) = Conc_Soluto_Old(nx-1,1:NY)
end subroutine concentracao_soluto
