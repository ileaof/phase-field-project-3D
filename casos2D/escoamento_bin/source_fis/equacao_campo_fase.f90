module fase_par
! versao paralela (etapa B), OpenMP.
! Diferencas numericas em relacao ao original (o modelo e o mesmo):
!  1) atualizacao de Jacobi: cada passada calcula phi_novo so a partir de phi_velho
!     (o original atualizava no lugar, varrendo i e j -> resultado dependia da ordem e nao paraleliza).
!     As DUAS passadas por passo do original (Do N=1,2, uma por TETA_0(:,:,N)) foram mantidas.
!  2) ruido: hash por (i,j,passada,it) (mesmo gerador pseudo_random do codigo 3D), uniforme em [0,1)
!     como o random() do original -> mesmo ruido de media positiva, independente do numero de threads.
!  3) bloco TX retirado: TX so era usado no proprio teste (codigo morto; no caso F estourava o array).
!  4) DPP nao e mais calculado (so servia a subrotina temperatura, que nao entra em phi nem c).
use variaveis, only: nx, ny, dx, dy, E0, w0, M0, DELTA_T, DELTA_EPSLON, ANI, TETA_0, AAA, Ke, Tm, Me, R, Vm, &
                     TP, Cs_eq, Cl_eq, it, phase_field_old, phase_field_new, conc_soluto_old, &
                     T0, gradT, velT, nvarr, iruido, yoff
implicit none
double precision, allocatable :: cA0(:,:,:), sA0(:,:,:)
double precision, parameter :: small = 1.d-23
contains

  pure function hash01(i, j, k, it, salt) result(ran)
    integer, intent(in) :: i, j, k, it, salt
    double precision :: ran
    integer(kind=8) :: hval
    integer(kind=8), parameter :: C1 = int(z'ff51afd7ed558ccd',8)
    integer(kind=8), parameter :: C2 = int(z'c4ceb9fe1a85ec53',8)
    integer(kind=8), parameter :: MASK63 = int(z'7fffffffffffffff',8)
    hval = int(i,8)*2654435761_8 + int(j,8)*2246822519_8 + int(k,8)*3266489917_8 &
         + int(it,8)*668265263_8 + int(salt,8)*374761393_8 + 1_8
    hval = ieor(hval, ishft(hval,-33)); hval = hval*C1
    hval = ieor(hval, ishft(hval,-33)); hval = hval*C2
    hval = ieor(hval, ishft(hval,-33))
    ran = real(iand(hval, MASK63), 8)/real(MASK63, 8)
  end function hash01

  pure subroutine face(gx, gy, cq, sq, eps, epsl)
    double precision, intent(in)  :: gx, gy, cq, sq
    double precision, intent(out) :: eps, epsl
    double precision :: x, x2, y2, r4, c4, s4, th
    x = gx + small
    if (ANI == 4.d0) then
      x2 = x*x; y2 = gy*gy; r4 = (x2 + y2)*(x2 + y2)
      c4 = (x2*x2 - 6.d0*x2*y2 + y2*y2)/r4
      s4 = 4.d0*x*gy*(x2 - y2)/r4
    else
      th = datan(gy/x); c4 = dcos(ANI*th); s4 = dsin(ANI*th)
    end if
    eps  =  E0*(1.d0 + DELTA_EPSLON*(c4*cq + s4*sq))
    epsl = -E0*DELTA_EPSLON*ANI*(s4*cq - c4*sq)
  end subroutine face

  pure function phi_novo(i, j, N, HL, CSeq1, CLeq1) result(pnew)
    integer, intent(in) :: i, j, N
    double precision, intent(in) :: HL, CSeq1, CLeq1
    double precision :: pnew
    double precision :: PP, PN, PS, PE, PW, PNW, PSW, PNE, PSE, cq, sq
    double precision :: epE, epEl, epW, epWl, epN, epNl, epS, epSl, AA, BB, CC, DD, EE, FF, GG
    double precision :: idx2, idy2, i4xy, MdT, gl, hl1, h, CLP, CSP, ran
    idx2 = 1.d0/(dx*dx); idy2 = 1.d0/(dy*dy); i4xy = 0.25d0/(dx*dy); MdT = M0*DELTA_T
    PP = phase_field_old(i,j)
    PN = phase_field_old(i,j+1); PS = phase_field_old(i,j-1)
    PE = phase_field_old(i+1,j); PW = phase_field_old(i-1,j)
    PNW = phase_field_old(i-1,j+1); PSW = phase_field_old(i-1,j-1)
    PNE = phase_field_old(i+1,j+1); PSE = phase_field_old(i+1,j-1)
    cq = cA0(i,j,N); sq = sA0(i,j,N)
    call face((phase_field_old(i+2,j)-PP)*0.5d0/dx, (PNE-PSE)*0.5d0/dy, cq, sq, epE, epEl)
    call face((PP-phase_field_old(i-2,j))*0.5d0/dx, (PNW-PSW)*0.5d0/dy, cq, sq, epW, epWl)
    call face((PNE-PNW)*0.5d0/dx, (phase_field_old(i,j+2)-PP)*0.5d0/dy, cq, sq, epN, epNl)
    call face((PSE-PSW)*0.5d0/dx, (PP-phase_field_old(i,j-2))*0.5d0/dy, cq, sq, epS, epSl)
    AA = i4xy*(PNE*(epN*epNl - epE*epEl) + PSE*(epE*epEl - epS*epSl) + PNW*(epW*epWl - epN*epNl) + PSW*(epS*epSl - epW*epWl))
    BB = PN*(i4xy*(epW*epWl - epE*epEl) + epN*epN*idy2)
    CC = PS*(i4xy*(epE*epEl - epW*epWl) + epS*epS*idy2)
    DD = PE*(i4xy*(epN*epNl - epS*epSl) + epE*epE*idx2)
    EE = PW*(i4xy*(epS*epSl - epN*epNl) + epW*epW*idx2)
    FF = PP*(-idx2*(epE*epE + epW*epW) - idy2*(epN*epN + epS*epS) + 1.d0/MdT)
    gl  = 2.d0*PP*(1.d0-PP)*(1.d0-PP) - 2.d0*PP*PP*(1.d0-PP)
    hl1 = 30.d0*PP*PP*(1.d0-PP)*(1.d0-PP)        ! source_fis: h quintico (o cubico deixa o liquido instavel com dT > ~0,7 K)
    h   = PP*PP*PP*(10.d0-15.d0*PP+6.d0*PP*PP)    ! source_fis: h quintico
    CLP = conc_soluto_old(i,j)/(Ke*h + (1.d0-h))
    CSP = Ke*CLP
    GG  = -w0*gl + HL*hl1*log(abs((CSeq1*(1.d0-CLP))/(CLeq1*(1.d0-CSP))))
    ran = hash01(i, j, N, it, 1)
    if (iruido == 1) ran = 2.d0*ran - 1.d0   ! source_fis: ruido de media zero
    pnew = MdT*(AA+BB+CC+DD+EE+FF+GG) + ran*AAA*16.d0*(PP*PP)*(1.d0-PP)*(1.d0-PP)
    pnew = max(0.d0, min(1.d0, pnew))
  end function phi_novo
end module fase_par

subroutine equacao_campo_fase
use fase_par
implicit none
integer :: i, j, N
double precision :: HL, CSeq1, CLeq1, Tj, HLj, CSj, CLj

if (.not. allocated(cA0)) then
   allocate(cA0(nx,ny,2), sA0(nx,ny,2))
   cA0 = dcos(ANI*TETA_0); sA0 = dsin(ANI*TETA_0)
end if

Cs_eq = ((Tm-TP)*Ke)/Me
Cl_eq = (Tm-TP)/Me
CSeq1 = 1.d0 - Cs_eq; CLeq1 = 1.d0 - Cl_eq
HL = R*TP/Vm

!$omp parallel do private(i) schedule(dynamic,8)
do j = 1, ny
  phase_field_new(:,j) = phase_field_old(:,j)
end do
!$omp end parallel do
do N = 1, nvarr
  !$omp parallel do private(i, Tj, HLj, CSj, CLj) schedule(dynamic,8)
  do j = 3, ny-2
    if (gradT > 0.d0) then
      ! source_fis: temperatura congelada T(y,t) = T0 + gradT*(y - velT*t), y = (j-1)*dy, t = it*DELTA_T
      Tj  = T0 + gradT*((j-1)*dy + yoff - velT*it*DELTA_T)
      HLj = R*Tj/Vm
      CSj = 1.d0 - (Tm-Tj)*Ke/Me
      CLj = 1.d0 - (Tm-Tj)/Me
    else
      HLj = HL; CSj = CSeq1; CLj = CLeq1
    end if
    do i = 3, nx-2
      phase_field_new(i,j) = phi_novo(i, j, min(N,2), HLj, CSj, CLj)
    end do
  end do
  !$omp end parallel do
  !$omp parallel do private(i) schedule(dynamic,8)
  do j = 3, ny-2
    do i = 3, nx-2
      phase_field_old(i,j) = phase_field_new(i,j)
    end do
  end do
  !$omp end parallel do
end do

!=========  Decoracao do contorno (igual ao original) ==============================
phase_field_new(1:NX,1)    = phase_field_new(1:NX,2)
phase_field_new(1:NX,2)    = phase_field_new(1:NX,3)
phase_field_new(1:NX,ny)   = phase_field_new(1:NX,ny-1)
phase_field_new(1:NX,ny-1) = phase_field_new(1:NX,ny-2)
phase_field_new(1,1:NY)    = phase_field_new(2,1:NY)
phase_field_new(2,1:NY)    = phase_field_new(3,1:NY)
phase_field_new(nx,1:NY)   = phase_field_new(nx-1,1:NY)
phase_field_new(nx-1,1:NY) = phase_field_new(nx-2,1:NY)

if (mod(it,100) == 0) write(*,4635) phase_field_old(nx/2,10), tp, phase_field_old(nx/2,100)
4635  FORMAT(9(1X,e14.4))
end subroutine equacao_campo_fase
