! ============================================================================
! kernels_gpu.f90 -- escoamento_ter na GPU (OpenMP target, nvfortran -mp=gpu). Os campos ficam na GPU
! durante toda a rodada (principal_gpu.f90); so voltam ao host nas saidas.
!  fase_gpu      : mesma equacao de equacao_campo_fase.f90 (2 varreduras de Jacobi por passo, como o
!                  paralelo = 1 da CPU), com a aritmetica da anisotropia e do incremento em FP32, como a
!                  variante FP32 do escoamento_bin (source_esc/equacao_campo_fase32.f90):
!                  - phi e c guardados em FP64; diferencas entre vizinhos em FP64, depois FP32;
!                  - forma de INCREMENTO phi_novo = phi + M dt (termos) (sem o cancelamento de phi/(M dt));
!                  - anisotropia de 4 pontas por polinomio em (gx, gy), igual a cos/sin(4 atan(gy/gx));
!                  - termo quimico do ternario dS_v h'(T_L(cl1,cl2) - T) com T_L e cl em FP64;
!                  - ruido ruido_hash(i,j,it,N), o mesmo da CPU com paralelo = 1.
!  solutos_gpu   : difusao_comp de ternario2d.f90 (KKS, D_sol no eutetico, advecao) sem mudar a conta.
!  eutetico_gpu  : eutetico_passo de eutetico2d.f90 sem mudar a conta.
!  escoamento_gpu: entradas do escoamento (phis, drho) como atualiza_escoamento do principal da CPU.
! ============================================================================
module kernels_gpu
use variaveis
implicit none
integer, parameter :: sp = kind(1.0)
double precision, allocatable :: EP(:,:), EPL(:,:)

contains

subroutine kernels_inicia()
  allocate(EP(nx,ny), EPL(nx,ny))
  EP = 0.d0; EPL = 0.d0
  !$omp target enter data map(to: EP, EPL)
end subroutine kernels_inicia

pure subroutine face32(gx, gy, cq, sq, E0s, DEPS, ANIs, eps, epsl)
  !$omp declare target
  real(sp), intent(in)  :: gx, gy, cq, sq, E0s, DEPS, ANIs
  real(sp), intent(out) :: eps, epsl
  real(sp), parameter :: smalls = 1.e-6
  real(sp) :: x, x2, y2, r4, c4, s4, th
  x = gx + smalls
  if (ANIs == 4.0) then
    x2 = x*x; y2 = gy*gy; r4 = 1.0/((x2 + y2)*(x2 + y2))
    c4 = (x2*x2 - 6.0*x2*y2 + y2*y2)*r4
    s4 = 4.0*x*gy*(x2 - y2)*r4
  else
    th = atan(gy/x); c4 = cos(ANIs*th); s4 = sin(ANIs*th)
  end if
  eps  =  E0s*(1.0 + DEPS*(c4*cq + s4*sq))
  epsl = -E0s*DEPS*ANIs*(s4*cq - c4*sq)
end subroutine face32


subroutine fase_gpu()
  integer :: ii, jj, NN, nnx, nny, itl, rtl, eul, hql
  double precision :: MdT, TPl, Gzl, dyl, dSl, PP, hd, c1, c2, TLc, Tj, ps
  real(sp) :: cq, sq, idx2, idy2, i4xy, rdx, rdy, E0l, DEPS, ANIl, w0l, AAAl
  real(sp) :: P, dN, dS, dE, dW, PNW, PSW, PNE, PSE
  real(sp) :: epE, epEl, epW, epWl, epN, epNl, epS, epSl, AAs, BBs, GGs, gl, hl1, ranl, inc, gxs, gys, ep1, ep2

  nnx = nx; nny = ny; itl = it; rtl = ruido_tipo; eul = eutetico; hql = h_quintico
  idx2 = real(1.d0/(dx*dx), sp); idy2 = real(1.d0/(dy*dy), sp); i4xy = real(0.25d0/(dx*dy), sp)
  rdx = real(0.5d0/dx, sp); rdy = real(0.5d0/dy, sp)
  MdT = M0*DELTA_T
  E0l = real(E0, sp); DEPS = real(DELTA_EPSLON, sp); ANIl = real(ANI, sp); w0l = real(w0, sp); AAAl = real(AAA, sp)
  TPl = TP; Gzl = G_z; dyl = dy; dSl = dS_v
  cq = real(dcos(ANI*TETA_0(1,1,1)), sp); sq = real(dsin(ANI*TETA_0(1,1,1)), sp)

  !$omp target teams distribute parallel do collapse(2)
  do jj = 1, nny
    do ii = 1, nnx
      phase_field_new(ii,jj) = phase_field_old(ii,jj)
    end do
  end do

  do NN = 1, 2
    !$omp target teams distribute parallel do collapse(2) private(gxs, gys, ep1, ep2)
    do jj = 2, nny-1
      do ii = 2, nnx-1
        gxs = real(phase_field_old(ii+1,jj)-phase_field_old(ii-1,jj), sp)*rdx
        gys = real(phase_field_old(ii,jj+1)-phase_field_old(ii,jj-1), sp)*rdy
        call face32(gxs, gys, cq, sq, E0l, DEPS, ANIl, ep1, ep2)
        EP(ii,jj) = ep1; EPL(ii,jj) = ep2
      end do
    end do
    !$omp target teams distribute parallel do collapse(2) &
    !$omp private(PP,P,dN,dS,dE,dW,PNW,PSW,PNE,PSE,epE,epEl,epW,epWl,epN,epNl,epS,epSl, &
    !$omp         AAs,BBs,GGs,gl,hl1,ranl,inc,hd,c1,c2,TLc,Tj,ps)
    do jj = 3, nny-2
      do ii = 3, nnx-2
        PP = phase_field_old(ii,jj); P = real(PP, sp)
        dN = real(phase_field_old(ii,jj+1)-PP, sp); dS = real(phase_field_old(ii,jj-1)-PP, sp)
        dE = real(phase_field_old(ii+1,jj)-PP, sp); dW = real(phase_field_old(ii-1,jj)-PP, sp)
        PNW = real(phase_field_old(ii-1,jj+1), sp); PSW = real(phase_field_old(ii-1,jj-1), sp)
        PNE = real(phase_field_old(ii+1,jj+1), sp); PSE = real(phase_field_old(ii+1,jj-1), sp)
        epE = real(EP(ii+1,jj), sp); epEl = real(EPL(ii+1,jj), sp); epW = real(EP(ii-1,jj), sp); epWl = real(EPL(ii-1,jj), sp)
        epN = real(EP(ii,jj+1), sp); epNl = real(EPL(ii,jj+1), sp); epS = real(EP(ii,jj-1), sp); epSl = real(EPL(ii,jj-1), sp)
        AAs = i4xy*(PNE*(epN*epNl - epE*epEl) + PSE*(epE*epEl - epS*epSl) + PNW*(epW*epWl - epN*epNl) + PSW*(epS*epSl - epW*epWl))
        BBs = i4xy*( dN*(epW*epWl - epE*epEl) + dS*(epE*epEl - epW*epWl) + dE*(epN*epNl - epS*epSl) + dW*(epS*epSl - epN*epNl) ) &
            + idy2*(epN*epN*dN + epS*epS*dS) + idx2*(epE*epE*dE + epW*epW*dW)
        gl = 2.0*P*(1.0-P)*(1.0-P) - 2.0*P*P*(1.0-P)
        if (hql == 1) then
          hl1 = 30.0*P*P*(1.0-P)*(1.0-P)
        else
          hl1 = 2.0*P*(3.0-2.0*P) - 2.0*P*P
        end if
        hd  = h_de(PP)
        c1  = cl_ter(conc_soluto_old(ii,jj), hd, 1)
        c2  = cl_ter(conc2_old(ii,jj), hd, 2)
        Tj  = TPl + Gzl*dble(jj-1)*dyl
        TLc = T_liq(c1, c2) - Tj
        GGs = -w0l*gl + real(dSl*TLc, sp)*hl1
        ranl = ruido_hash(ii, jj, itl, NN)
        if (rtl == 1) ranl = 2.0*ranl - 1.0
        inc = real(MdT, sp)*(AAs + BBs + GGs) + ranl*AAAl*16.0*(P*P)*(1.0-P)*(1.0-P)
        ps = 0.d0
        if (eul == 1) ps = psi_old(ii,jj)
        phase_field_new(ii,jj) = max(0.d0, min(1.d0, PP + (1.d0-ps)*real(inc, 8)))
      end do
    end do
    !$omp target teams distribute parallel do collapse(2)
    do jj = 3, nny-2
      do ii = 3, nnx-2
        phase_field_old(ii,jj) = phase_field_new(ii,jj)
      end do
    end do
  end do

  ! decoracao do contorno (igual ao original; a ordem importa nos cantos)
  !$omp target teams distribute parallel do
  do ii = 1, nnx
    phase_field_new(ii,1) = phase_field_new(ii,2)
    phase_field_new(ii,2) = phase_field_new(ii,3)
    phase_field_new(ii,nny) = phase_field_new(ii,nny-1)
    phase_field_new(ii,nny-1) = phase_field_new(ii,nny-2)
  end do
  !$omp target teams distribute parallel do
  do jj = 1, nny
    phase_field_new(1,jj) = phase_field_new(2,jj)
    phase_field_new(2,jj) = phase_field_new(3,jj)
    phase_field_new(nnx,jj) = phase_field_new(nnx-1,jj)
    phase_field_new(nnx-1,jj) = phase_field_new(nnx-2,jj)
  end do
end subroutine fase_gpu


! Difusao + advecao de um soluto (como difusao_comp de ternario2d.f90). com_esc: q do escoamento.
subroutine soluto_gpu(co, cn, comp, Dl, Ds, com_esc)
  use escoamento, only: qx, qy
  double precision, intent(inout) :: co(:,:), cn(:,:)
  integer, intent(in) :: comp
  double precision, intent(in) :: Dl, Ds
  logical, intent(in) :: com_esc
  integer :: ii, jj, nnx, nny, eul
  double precision :: hP, hE, hW, hN, hS, lP, lE, lW, lN, lS, sP, sE, sW, sN, sS
  double precision :: fe, fw, fn, fs, hf, adv, DlE, DlW, DlN, DlS, dt, ix2, iy2, rdx1, rdy1

  nnx = nx; nny = ny; eul = eutetico; dt = DELTA_T
  ix2 = 1.d0/(dx*dx); iy2 = 1.d0/(dy*dy); rdx1 = 1.d0/dx; rdy1 = 1.d0/dy

  !$omp target teams distribute parallel do collapse(2) private(hP)
  do jj = 1, nny
    do ii = 1, nnx
      cn(ii,jj) = co(ii,jj)
      hP = h_de(phase_field_old(ii,jj))
      tmp_cl(ii,jj) = cl_ter(co(ii,jj), hP, comp)
      tmp_cs(ii,jj) = k_ter(tmp_cl(ii,jj), comp)*tmp_cl(ii,jj)
    end do
  end do

  !$omp target teams distribute parallel do collapse(2) &
  !$omp private(hP,hE,hW,hN,hS,lP,lE,lW,lN,lS,sP,sE,sW,sN,sS,fe,fw,fn,fs,hf,adv,DlE,DlW,DlN,DlS)
  do jj = 2, nny-1
    do ii = 2, nnx-1
      hP = h_de(phase_field_old(ii,jj))
      hE = h_de(phase_field_old(ii+1,jj)) ; hW = h_de(phase_field_old(ii-1,jj))
      hN = h_de(phase_field_old(ii,jj+1)) ; hS = h_de(phase_field_old(ii,jj-1))
      lP = tmp_cl(ii,jj)   ; sP = tmp_cs(ii,jj)
      lE = tmp_cl(ii+1,jj) ; sE = tmp_cs(ii+1,jj)
      lW = tmp_cl(ii-1,jj) ; sW = tmp_cs(ii-1,jj)
      lN = tmp_cl(ii,jj+1) ; sN = tmp_cs(ii,jj+1)
      lS = tmp_cl(ii,jj-1) ; sS = tmp_cs(ii,jj-1)
      if (eul == 1) then
        DlE = Dl + (Ds-Dl)*0.5d0*(psi_old(ii,jj)+psi_old(ii+1,jj)) ; DlW = Dl + (Ds-Dl)*0.5d0*(psi_old(ii,jj)+psi_old(ii-1,jj))
        DlN = Dl + (Ds-Dl)*0.5d0*(psi_old(ii,jj)+psi_old(ii,jj+1)) ; DlS = Dl + (Ds-Dl)*0.5d0*(psi_old(ii,jj)+psi_old(ii,jj-1))
      else
        DlE = Dl ; DlW = Dl ; DlN = Dl ; DlS = Dl
      end if
      hf = 0.5d0*(hP+hE) ; fe = DlE*(1.d0-hf)*(lE-lP) + Ds*hf*(sE-sP)
      hf = 0.5d0*(hP+hW) ; fw = DlW*(1.d0-hf)*(lP-lW) + Ds*hf*(sP-sW)
      hf = 0.5d0*(hP+hN) ; fn = DlN*(1.d0-hf)*(lN-lP) + Ds*hf*(sN-sP)
      hf = 0.5d0*(hP+hS) ; fs = DlS*(1.d0-hf)*(lP-lS) + Ds*hf*(sP-sS)
      if (ii == 2)     fw = 0.d0
      if (ii == nnx-1) fe = 0.d0
      if (jj == 2)     fs = 0.d0
      if (jj == nny-1) fn = 0.d0
      adv = 0.d0
      if (com_esc) adv = ( qx(ii-1,jj-1)*0.5d0*(lP+lE) - qx(ii-2,jj-1)*0.5d0*(lW+lP) )*rdx1 &
                       + ( qy(ii-1,jj-1)*0.5d0*(lP+lN) - qy(ii-1,jj-2)*0.5d0*(lS+lP) )*rdy1
      cn(ii,jj) = co(ii,jj) + dt*( ix2*(fe-fw) + iy2*(fn-fs) - adv )
    end do
  end do

  ! co = cn ; bordas de cn copiadas do interior de co (como difusao_comp)
  !$omp target teams distribute parallel do collapse(2)
  do jj = 1, nny
    do ii = 1, nnx
      co(ii,jj) = cn(ii,jj)
    end do
  end do
  !$omp target teams distribute parallel do
  do ii = 1, nnx
    cn(ii,1) = co(ii,2) ; cn(ii,nny) = co(ii,nny-1)
  end do
  !$omp target teams distribute parallel do
  do jj = 1, nny
    cn(1,jj) = co(2,jj) ; cn(nnx,jj) = co(nnx-1,jj)
  end do
end subroutine soluto_gpu


subroutine solutos_gpu()
  integer :: ii, jj
  call soluto_gpu(conc_soluto_old, conc_soluto_new, 1, Dliq_1, Dsol_1, esc_liga == 1)
  call soluto_gpu(conc2_old,       conc2_new,       2, Dliq_2, Dsol_2, esc_liga == 1)
  !$omp target teams distribute parallel do collapse(2)
  do jj = 1, ny
    do ii = 1, nx
      conc2_old(ii,jj) = conc2_new(ii,jj)
    end do
  end do
end subroutine solutos_gpu


subroutine eutetico_gpu()
  integer :: ii, jj, nnx, nny
  double precision :: qP, qE, qW, qN, qS, fi, hh, x1, x2, dTe, vv, lap, gx, gy, gm, gmin
  double precision :: nE, nW, nN, nS, divn, rhs, pnew, TPl, Gzl, dxl, dyl, dtl, mul, Vmx, dTnl, Gaml, dell
  nnx = nx; nny = ny; TPl = TP; Gzl = G_z; dxl = dx; dyl = dy; dtl = DELTA_T
  mul = mu_eut; Vmx = Vmax_eut; dTnl = dTn_eut; Gaml = Gam_eut; dell = del_eut
  gmin = 1.d-3/dx
  !$omp target teams distribute parallel do collapse(2) &
  !$omp private(qP,qE,qW,qN,qS,fi,hh,x1,x2,dTe,vv,lap,gx,gy,gm,nE,nW,nN,nS,divn,rhs,pnew)
  do jj = 2, nny-1
    do ii = 2, nnx-1
      qP = psi_old(ii,jj)
      qE = psi_old(ii+1,jj) ; qW = psi_old(ii-1,jj)
      qN = psi_old(ii,jj+1) ; qS = psi_old(ii,jj-1)
      fi = max(0.d0, min(1.d0, phase_field_new(ii,jj)))
      hh = h_de(fi)
      x1 = cl_ter(conc_soluto_new(ii,jj), hh, 1)
      x2 = cl_ter(conc2_new(ii,jj), hh, 2)
      dTe = T_seg(x1, x2) - (TPl + Gzl*dble(jj-1)*dyl)
      vv = 0.d0
      if (dTe > 0.d0) vv = min(Vmx, mul*dTe*dTe)
      lap = (qE-2.d0*qP+qW)/(dxl*dxl) + (qN-2.d0*qP+qS)/(dyl*dyl)
      gx = (qE-qP)/dxl
      gy = (psi_old(ii,jj+1)-psi_old(ii,jj-1)+psi_old(ii+1,jj+1)-psi_old(ii+1,jj-1))/(4.d0*dyl)
      gm = sqrt(gx*gx+gy*gy) ; nE = 0.d0 ; if (gm > gmin) nE = gx/gm
      gx = (qP-qW)/dxl
      gy = (psi_old(ii,jj+1)-psi_old(ii,jj-1)+psi_old(ii-1,jj+1)-psi_old(ii-1,jj-1))/(4.d0*dyl)
      gm = sqrt(gx*gx+gy*gy) ; nW = 0.d0 ; if (gm > gmin) nW = gx/gm
      gy = (qN-qP)/dyl
      gx = (psi_old(ii+1,jj)-psi_old(ii-1,jj)+psi_old(ii+1,jj+1)-psi_old(ii-1,jj+1))/(4.d0*dxl)
      gm = sqrt(gx*gx+gy*gy) ; nN = 0.d0 ; if (gm > gmin) nN = gy/gm
      gy = (qP-qS)/dyl
      gx = (psi_old(ii+1,jj)-psi_old(ii-1,jj)+psi_old(ii+1,jj-1)-psi_old(ii-1,jj-1))/(4.d0*dxl)
      gm = sqrt(gx*gx+gy*gy) ; nS = 0.d0 ; if (gm > gmin) nS = gy/gm
      divn = (nE-nW)/dxl + (nN-nS)/dyl
      gx = (qE-qW)/(2.d0*dxl) ; gy = (qN-qS)/(2.d0*dyl)
      gm = sqrt(gx*gx+gy*gy)
      if (gm <= gmin) divn = 0.d0
      rhs = vv*qP*(1.d0-qP)/dell + Gaml*(lap - qP*(1.d0-qP)*(1.d0-2.d0*qP)/(dell*dell) - gm*divn)
      pnew = qP + dtl*(1.d0-fi)*rhs
      if (dTe >= dTnl .and. fi < 0.5d0) pnew = 1.d0
      psi_new(ii,jj) = max(0.d0, min(1.d0, pnew))
    end do
  end do
  !$omp target teams distribute parallel do
  do jj = 1, nny
    psi_new(1,jj) = psi_new(2,jj) ; psi_new(nnx,jj) = psi_new(nnx-1,jj)
  end do
  !$omp target teams distribute parallel do
  do ii = 1, nnx
    psi_new(ii,1) = psi_new(ii,2) ; psi_new(ii,nny) = psi_new(ii,nny-1)
  end do
  !$omp target teams distribute parallel do collapse(2)
  do jj = 1, nny
    do ii = 1, nnx
      psi_old(ii,jj) = psi_new(ii,jj)
    end do
  end do
end subroutine eutetico_gpu


! Entradas do escoamento na GPU (como atualiza_escoamento do principal da CPU), depois um passo.
subroutine escoamento_gpu()
  use escoamento, only: phis, drho, esc_passo
  integer :: ii, jj, nnx, nny, eul
  double precision :: P, hh, x1, x2, ms, w1, w2, w01, w02, Tc, Tref, TPl, Gzl, dyl, bT, b1, b2, m1, m2, ma
  nnx = nx; nny = ny; eul = eutetico; TPl = TP; Gzl = G_z; dyl = dy
  bT = esc_bT; b1 = esc_bC1; b2 = esc_bC2; m1 = M_1; m2 = M_2; ma = M_Al
  ms = x0_1*M_1 + x0_2*M_2 + (1.d0 - x0_1 - x0_2)*M_Al
  w01 = x0_1*M_1/ms; w02 = x0_2*M_2/ms
  Tref = T_liq(x0_1, x0_2)
  !$omp target teams distribute parallel do collapse(2) private(P, hh, x1, x2, ms, w1, w2, Tc)
  do jj = 2, nny-1
    do ii = 2, nnx-1
      P  = phase_field_old(ii,jj)
      hh = h_de(P)
      x1 = cl_ter(conc_soluto_old(ii,jj), hh, 1)
      x2 = cl_ter(conc2_old(ii,jj), hh, 2)
      ms = x1*m1 + x2*m2 + (1.d0 - x1 - x2)*ma
      w1 = x1*m1/ms; w2 = x2*m2/ms
      Tc = TPl + Gzl*(jj-1)*dyl
      phis(ii-1,jj-1) = P
      if (eul == 1) phis(ii-1,jj-1) = P + (1.d0 - P)*psi_old(ii,jj)
      drho(ii-1,jj-1) = -( bT*(Tc - Tref) + b1*(w1 - w01) + b2*(w2 - w02) )
    end do
  end do
  call esc_passo()
end subroutine escoamento_gpu


subroutine copia_old_gpu()
  integer :: ii, jj
  !$omp target teams distribute parallel do collapse(2)
  do jj = 1, ny
    do ii = 1, nx
      phase_field_old(ii,jj) = phase_field_new(ii,jj)
      conc_soluto_old(ii,jj) = conc_soluto_new(ii,jj)
    end do
  end do
end subroutine copia_old_gpu

end module kernels_gpu
