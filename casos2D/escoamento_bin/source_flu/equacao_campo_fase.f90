module fase_par
! source_gpu: mesma fase do source_fis (Jacobi, h quintico, ruido hash, T(y,t) congelada), com os
! lacos em OpenMP target (GPU com nvfortran -mp=gpu; com gfortran -fopenmp roda na CPU).
! Mudancas so de implementacao:
!  - os parametros escalares entram como variaveis locais (firstprivate) no kernel; as funcoes do
!    kernel recebem tudo por argumento (nada de variavel de modulo dentro da GPU);
!  - TETA_0 tem de ser uniforme (como em todas as entradas): cos/sin(ANI*TETA_0) viram escalares;
!  - os campos ficam na GPU o passo todo (mapeados em principal).
implicit none
! eps e eps' por no (cada face do esquema e um no vizinho: calcular uma vez em vez de 4 vezes)
double precision, allocatable :: EP(:,:), EPL(:,:)
contains

  pure function hash01(i, j, k, it, salt) result(ran)
    !$omp declare target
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

  pure subroutine face(gx, gy, cq, sq, E0, DEPS, ANI, eps, epsl)
    !$omp declare target
    double precision, intent(in)  :: gx, gy, cq, sq, E0, DEPS, ANI
    double precision, intent(out) :: eps, epsl
    double precision, parameter :: small = 1.d-23
    double precision :: x, x2, y2, r4, c4, s4, th
    x = gx + small
    if (ANI == 4.d0) then
      x2 = x*x; y2 = gy*gy; r4 = 1.d0/((x2 + y2)*(x2 + y2))   ! 1 divisao em vez de 2
      c4 = (x2*x2 - 6.d0*x2*y2 + y2*y2)*r4
      s4 = 4.d0*x*gy*(x2 - y2)*r4
    else
      th = datan(gy/x); c4 = dcos(ANI*th); s4 = dsin(ANI*th)
    end if
    eps  =  E0*(1.d0 + DEPS*(c4*cq + s4*sq))
    epsl = -E0*DEPS*ANI*(s4*cq - c4*sq)
  end subroutine face
end module fase_par

subroutine equacao_campo_fase
use variaveis, only: nx, ny, dx, dy, E0, w0, M0, DELTA_T, DELTA_EPSLON, ANI, TETA_0, AAA, Ke, Tm, Me, R, Vm, &
                     TP, Cs_eq, Cl_eq, it, phase_field_old, phase_field_new, conc_soluto_old, &
                     T0, gradT, velT, nvarr, iruido, yoff
use fase_par
use graos, only: gid, cqg, sqg
implicit none
integer :: i, j, N, nnx, nny, itl, iru
double precision :: HL, CSeq1, CLeq1, Tj, HLj, CSj, CLj
double precision :: cq, sq, idx2, idy2, i4xy, MdT, rdx, rdy, E0l, DEPS, ANIl, w0l, Kel, AAAl
double precision :: T0l, gTl, vTl, yofl, Tml, Mel, Rl, Vml, dyl, dtl, iMdT
double precision :: PP, PN, PS, PE, PW, PNW, PSW, PNE, PSE
double precision :: epE, epEl, epW, epWl, epN, epNl, epS, epSl, AA, BB, CC, DD, EE, FF, GG
double precision :: gl, hl1, h, CLP, CSP, ran, pnew

Cs_eq = ((Tm-TP)*Ke)/Me
Cl_eq = (Tm-TP)/Me
CSeq1 = 1.d0 - Cs_eq; CLeq1 = 1.d0 - Cl_eq
HL = R*TP/Vm

nnx = nx; nny = ny; itl = it; iru = iruido
idx2 = 1.d0/(dx*dx); idy2 = 1.d0/(dy*dy); i4xy = 0.25d0/(dx*dy); MdT = M0*DELTA_T
rdx = 0.5d0/dx; rdy = 0.5d0/dy; iMdT = 1.d0/MdT
E0l = E0; DEPS = DELTA_EPSLON; ANIl = ANI; w0l = w0; Kel = Ke; AAAl = AAA
T0l = T0; gTl = gradT; vTl = velT; yofl = yoff; Tml = Tm; Mel = Me; Rl = R; Vml = Vm; dyl = dy; dtl = DELTA_T
cq = dcos(ANI*TETA_0(1,1,1)); sq = dsin(ANI*TETA_0(1,1,1))

!$omp target teams distribute parallel do collapse(2)
do j = 1, nny
  do i = 1, nnx
    phase_field_new(i,j) = phase_field_old(i,j)
  end do
end do

do N = 1, nvarr
  ! eps no no (i,j) com gradiente centrado: e exatamente o que o original avalia nas "faces"
  ! E/W/N/S das celulas vizinhas (mesmas operacoes -> mesmo resultado bit a bit)
  !$omp target teams distribute parallel do collapse(2)
  do j = 2, nny-1
    do i = 2, nnx-1
      call face((phase_field_old(i+1,j)-phase_field_old(i-1,j))*rdx, (phase_field_old(i,j+1)-phase_field_old(i,j-1))*rdy, &
                cqg(gid(i,j)), sqg(gid(i,j)), E0l, DEPS, ANIl, EP(i,j), EPL(i,j))
    end do
  end do
  !$omp target teams distribute parallel do collapse(2) &
  !$omp private(Tj,HLj,CSj,CLj,PP,PN,PS,PE,PW,PNW,PSW,PNE,PSE,epE,epEl,epW,epWl,epN,epNl,epS,epSl, &
  !$omp         AA,BB,CC,DD,EE,FF,GG,gl,hl1,h,CLP,CSP,ran,pnew)
  do j = 3, nny-2
    do i = 3, nnx-2
      if (gTl > 0.d0) then
        ! temperatura congelada T(y,t) = T0 + gradT*(y + yoff - velT*t)
        Tj  = T0l + gTl*((j-1)*dyl + yofl - vTl*itl*dtl)
        HLj = Rl*Tj/Vml
        CSj = 1.d0 - (Tml-Tj)*Kel/Mel
        CLj = 1.d0 - (Tml-Tj)/Mel
      else
        HLj = HL; CSj = CSeq1; CLj = CLeq1
      end if
      PP = phase_field_old(i,j)
      PN = phase_field_old(i,j+1); PS = phase_field_old(i,j-1)
      PE = phase_field_old(i+1,j); PW = phase_field_old(i-1,j)
      PNW = phase_field_old(i-1,j+1); PSW = phase_field_old(i-1,j-1)
      PNE = phase_field_old(i+1,j+1); PSE = phase_field_old(i+1,j-1)
      epE = EP(i+1,j); epEl = EPL(i+1,j); epW = EP(i-1,j); epWl = EPL(i-1,j)
      epN = EP(i,j+1); epNl = EPL(i,j+1); epS = EP(i,j-1); epSl = EPL(i,j-1)
      AA = i4xy*(PNE*(epN*epNl - epE*epEl) + PSE*(epE*epEl - epS*epSl) + PNW*(epW*epWl - epN*epNl) + PSW*(epS*epSl - epW*epWl))
      BB = PN*(i4xy*(epW*epWl - epE*epEl) + epN*epN*idy2)
      CC = PS*(i4xy*(epE*epEl - epW*epWl) + epS*epS*idy2)
      DD = PE*(i4xy*(epN*epNl - epS*epSl) + epE*epE*idx2)
      EE = PW*(i4xy*(epS*epSl - epN*epNl) + epW*epW*idx2)
      FF = PP*(-idx2*(epE*epE + epW*epW) - idy2*(epN*epN + epS*epS) + iMdT)
      gl  = 2.d0*PP*(1.d0-PP)*(1.d0-PP) - 2.d0*PP*PP*(1.d0-PP)
      hl1 = 30.d0*PP*PP*(1.d0-PP)*(1.d0-PP)        ! h quintico
      h   = PP*PP*PP*(10.d0-15.d0*PP+6.d0*PP*PP)
      CLP = conc_soluto_old(i,j)/(Kel*h + (1.d0-h))
      CSP = Kel*CLP
      GG  = -w0l*gl + HLj*hl1*log(abs((CSj*(1.d0-CLP))/(CLj*(1.d0-CSP))))
      ran = hash01(i, j, min(N,2), itl, 1)
      if (iru == 1) ran = 2.d0*ran - 1.d0
      pnew = MdT*(AA+BB+CC+DD+EE+FF+GG) + ran*AAAl*16.d0*(PP*PP)*(1.d0-PP)*(1.d0-PP)
      phase_field_new(i,j) = max(0.d0, min(1.d0, pnew))
    end do
  end do
  !$omp target teams distribute parallel do collapse(2)
  do j = 3, nny-2
    do i = 3, nnx-2
      phase_field_old(i,j) = phase_field_new(i,j)
    end do
  end do
end do

!=========  Decoracao do contorno (igual ao original; a ordem importa nos cantos) =========
!$omp target teams distribute parallel do
do i = 1, nnx
  phase_field_new(i,1) = phase_field_new(i,2)
  phase_field_new(i,2) = phase_field_new(i,3)
  phase_field_new(i,nny) = phase_field_new(i,nny-1)
  phase_field_new(i,nny-1) = phase_field_new(i,nny-2)
end do
!$omp target teams distribute parallel do
do j = 1, nny
  phase_field_new(1,j) = phase_field_new(2,j)
  phase_field_new(2,j) = phase_field_new(3,j)
  phase_field_new(nnx,j) = phase_field_new(nnx-1,j)
  phase_field_new(nnx-1,j) = phase_field_new(nnx-2,j)
end do

if (mod(it,1000) == 0) write(*,'(A,I9,A,F10.4,A,ES12.4)') 'it ', it, '  TP = ', TP, '  M0 = ', M0
end subroutine equacao_campo_fase
