module fase_par
! source_gpu, VARIANTE FP32 da fase (escolhida em build_gpu.sh com PREC=32). Mesmo modelo e mesmo esquema
! do equacao_campo_fase.f90 (FP64); muda so a aritmetica:
!  - phi e c continuam guardados em FP64; as diferencas entre vizinhos sao feitas em FP64 e depois
!    convertidas; o resto da conta (anisotropia, termo quimico, ruido) e em FP32;
!  - forma de INCREMENTO: phi_novo = phi + MdT*(termos), somado em FP64. Algebricamente igual a
!    MdT*(AA+...+FF+GG) do original (FF = phi*(-soma eps^2/dx^2 + 1/MdT)), mas sem o cancelamento
!    de phi/MdT, que em FP32 apagaria o incremento;
!  - small = 1e-6 1/m na anisotropia (gradientes tipicos ~1e5-1e7 1/m): em FP32 o 1e-23 do original
!    daria x^4 = 0 e 0/0 no liquido. Com gradiente nulo, c4 = 1 e s4 = 0 nos dois casos.
! Motivo: a RTX 4050 (laptop) faz FP32 ~64x mais rapido que FP64.
implicit none
integer, parameter :: sp = kind(1.0)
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

  pure subroutine face32(gx, gy, cq, sq, E0, DEPS, ANI, eps, epsl)
    !$omp declare target
    real(sp), intent(in)  :: gx, gy, cq, sq, E0, DEPS, ANI
    real(sp), intent(out) :: eps, epsl
    real(sp), parameter :: small = 1.e-6
    real(sp) :: x, x2, y2, r4, c4, s4, th
    x = gx + small
    if (ANI == 4.0) then
      x2 = x*x; y2 = gy*gy; r4 = 1.0/((x2 + y2)*(x2 + y2))
      c4 = (x2*x2 - 6.0*x2*y2 + y2*y2)*r4
      s4 = 4.0*x*gy*(x2 - y2)*r4
    else
      th = atan(gy/x); c4 = cos(ANI*th); s4 = sin(ANI*th)
    end if
    eps  =  E0*(1.0 + DEPS*(c4*cq + s4*sq))
    epsl = -E0*DEPS*ANI*(s4*cq - c4*sq)
  end subroutine face32
end module fase_par

subroutine equacao_campo_fase
use variaveis, only: nx, ny, dx, dy, E0, w0, M0, DELTA_T, DELTA_EPSLON, ANI, TETA_0, AAA, Ke, Tm, Me, R, Vm, &
                     TP, Cs_eq, Cl_eq, it, phase_field_old, phase_field_new, conc_soluto_old, &
                     T0, gradT, velT, nvarr, iruido, yoff
use fase_par
use graos, only: gid, cqg, sqg
implicit none
integer :: i, j, N, nnx, nny, itl, iru
double precision :: HL, CSeq1, CLeq1, Tj, MdT, T0l, gTl, vTl, yofl, dyl, dtl, PP
real(sp) :: HLj, CSj, CLj, HLs, CSs, CLs, Rs, Vms, Tms, Mes
real(sp) :: cq, sq, idx2, idy2, i4xy, rdx, rdy, E0l, DEPS, ANIl, w0l, Kel, AAAl
real(sp) :: P, dN, dS, dE, dW, PNW, PSW, PNE, PSE
real(sp) :: epE, epEl, epW, epWl, epN, epNl, epS, epSl, AA, BB, GG
real(sp) :: gl, hl1, h, CLP, CSP, ran, inc, gxs, gys, ep1, ep2

Cs_eq = ((Tm-TP)*Ke)/Me
Cl_eq = (Tm-TP)/Me
CSeq1 = 1.d0 - Cs_eq; CLeq1 = 1.d0 - Cl_eq
HL = R*TP/Vm

nnx = nx; nny = ny; itl = it; iru = iruido
idx2 = real(1.d0/(dx*dx), sp); idy2 = real(1.d0/(dy*dy), sp); i4xy = real(0.25d0/(dx*dy), sp)
MdT = M0*DELTA_T
rdx = real(0.5d0/dx, sp); rdy = real(0.5d0/dy, sp)
E0l = real(E0, sp); DEPS = real(DELTA_EPSLON, sp); ANIl = real(ANI, sp); w0l = real(w0, sp)
Kel = real(Ke, sp); AAAl = real(AAA, sp)
T0l = T0; gTl = gradT; vTl = velT; yofl = yoff; dyl = dy; dtl = DELTA_T
Rs = real(R, sp); Vms = real(Vm, sp); Tms = real(Tm, sp); Mes = real(Me, sp)
HLs = real(HL, sp); CSs = real(CSeq1, sp); CLs = real(CLeq1, sp)
cq = real(dcos(ANI*TETA_0(1,1,1)), sp); sq = real(dsin(ANI*TETA_0(1,1,1)), sp)

!$omp target teams distribute parallel do collapse(2)
do j = 1, nny
  do i = 1, nnx
    phase_field_new(i,j) = phase_field_old(i,j)
  end do
end do

do N = 1, nvarr
  ! source_flu: orientacao do grao da celula (gid = 0 -> a da frente colunar)
  !$omp target teams distribute parallel do collapse(2) private(gxs, gys, ep1, ep2, cq, sq)
  do j = 2, nny-1
    do i = 2, nnx-1
      gxs = real(phase_field_old(i+1,j)-phase_field_old(i-1,j), sp)*rdx
      gys = real(phase_field_old(i,j+1)-phase_field_old(i,j-1), sp)*rdy
      cq = real(cqg(gid(i,j)), sp); sq = real(sqg(gid(i,j)), sp)
      call face32(gxs, gys, cq, sq, E0l, DEPS, ANIl, ep1, ep2)
      EP(i,j) = ep1; EPL(i,j) = ep2
    end do
  end do
  !$omp target teams distribute parallel do collapse(2) &
  !$omp private(Tj,HLj,CSj,CLj,PP,P,dN,dS,dE,dW,PNW,PSW,PNE,PSE,epE,epEl,epW,epWl,epN,epNl,epS,epSl, &
  !$omp         AA,BB,GG,gl,hl1,h,CLP,CSP,ran,inc)
  do j = 3, nny-2
    do i = 3, nnx-2
      if (gTl > 0.d0) then
        Tj  = T0l + gTl*((j-1)*dyl + yofl - vTl*itl*dtl)
        HLj = Rs*real(Tj, sp)/Vms
        CSj = 1.0 - (Tms-real(Tj, sp))*Kel/Mes
        CLj = 1.0 - (Tms-real(Tj, sp))/Mes
      else
        HLj = HLs; CSj = CSs; CLj = CLs
      end if
      PP = phase_field_old(i,j); P = real(PP, sp)
      dN = real(phase_field_old(i,j+1)-PP, sp); dS = real(phase_field_old(i,j-1)-PP, sp)
      dE = real(phase_field_old(i+1,j)-PP, sp); dW = real(phase_field_old(i-1,j)-PP, sp)
      PNW = real(phase_field_old(i-1,j+1), sp); PSW = real(phase_field_old(i-1,j-1), sp)
      PNE = real(phase_field_old(i+1,j+1), sp); PSE = real(phase_field_old(i+1,j-1), sp)
      epE = real(EP(i+1,j), sp); epEl = real(EPL(i+1,j), sp); epW = real(EP(i-1,j), sp); epWl = real(EPL(i-1,j), sp)
      epN = real(EP(i,j+1), sp); epNl = real(EPL(i,j+1), sp); epS = real(EP(i,j-1), sp); epSl = real(EPL(i,j-1), sp)
      ! termos cruzados (AA e as partes i4xy de BB..EE do original, com P = P_viz - P + P; os P somam zero)
      AA = i4xy*(PNE*(epN*epNl - epE*epEl) + PSE*(epE*epEl - epS*epSl) + PNW*(epW*epWl - epN*epNl) + PSW*(epS*epSl - epW*epWl))
      BB = i4xy*( dN*(epW*epWl - epE*epEl) + dS*(epE*epEl - epW*epWl) + dE*(epN*epNl - epS*epSl) + dW*(epS*epSl - epN*epNl) ) &
         + idy2*(epN*epN*dN + epS*epS*dS) + idx2*(epE*epE*dE + epW*epW*dW)
      gl  = 2.0*P*(1.0-P)*(1.0-P) - 2.0*P*P*(1.0-P)
      hl1 = 30.0*P*P*(1.0-P)*(1.0-P)
      h   = P*P*P*(10.0-15.0*P+6.0*P*P)
      CLP = real(conc_soluto_old(i,j), sp)/(Kel*h + (1.0-h))
      CSP = Kel*CLP
      GG  = -w0l*gl + HLj*hl1*log(abs((CSj*(1.0-CLP))/(CLj*(1.0-CSP))))
      ran = real(hash01(i, j, min(N,2), itl, 1), sp)
      if (iru == 1) ran = 2.0*ran - 1.0
      inc = real(MdT, sp)*(AA + BB + GG) + ran*AAAl*16.0*(P*P)*(1.0-P)*(1.0-P)
      phase_field_new(i,j) = max(0.d0, min(1.d0, PP + real(inc, 8)))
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
