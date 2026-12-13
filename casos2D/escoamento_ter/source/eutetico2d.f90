! ============================================================================
! eutetico2d.f90 -- escoamento_ter: fechamento eutetico do ternario Al-Cu-Si (2D, T(y) = TP + G y)
! ----------------------------------------------------------------------------
! Mesmo esquema do modulo eutetico do 3D binario (ramo eutetico, source/eutetico.f90), com:
!  - forca motriz local dTe = T_2(cl_1, cl_2) - T, em que T_2 = max(T_Si, T_theta) e o liquidus da
!    segunda fase (Si ou Al2Cu) na composicao local do liquido (tabelas de eutetico.dat, pycalphad);
!    dTe > 0: liquido supersaturado na segunda fase -> o eutetico (alfa + Si, alfa + theta ou
!    alfa + theta + Si) pode crescer. O tipo e identificado depois pela composicao congelada.
!  - psi = fracao do liquido local que virou eutetico (homogeneizado: as lamelas nao sao resolvidas);
!    Ke = 1 (o eutetico guarda a composicao local), D -> D_sol no eutetico, alfa congelada
!    (equacao_campo_fase), solido no escoamento (phis = phi + (1-phi) psi).
!  - Velocidade da frente: V = mu_eut dTe^2 (extremo de Jackson-Hunt), limitada a Vmax_eut.
!  - Nucleacao: psi = 1 onde dTe >= dTn_eut e phi < 0,5 (todas as celulas).
!  - Frente: Sun e Beckermann (J. Comput. Phys. 220, 2007, 626), sem movimento por curvatura:
!      dpsi/dt = (1-phi) [ V psi(1-psi)/del + Gam (lap psi - psi(1-psi)(1-2psi)/del^2
!                                               - |grad psi| div(grad psi/|grad psi|)) ]
! Linha opcional do entrada.dat (em qualquer posicao apos a do reinicio):
!   eutetico  1  mu_eut  dTn_eut           (m/(s K^2), K)
! ============================================================================

subroutine ler_eutetico
use variaveis
implicit none
integer :: iu, a
open(newunit=iu, file='eutetico.dat', status='old', action='read')
read(iu,*)
read(iu,*) nE1, nE2
if (max(nE1,nE2) > NEMAX) stop 'eutetico.dat: tabela maior que NEMAX'
read(iu,*) xE1(1:nE1)
read(iu,*) xE2(1:nE2)
do a = 1, nE1
  read(iu,*) TSi_tab(a,1:nE2)
end do
do a = 1, nE1
  read(iu,*) Tth_tab(a,1:nE2)
end do
close(iu)
write(*,"('Eutetico: tabelas T_Si, T_theta ',I0,' x ',I0,'  x_Cu ',F6.3,'-',F6.3,'  x_Si ',F6.3,'-',F6.3)") &
      nE1, nE2, xE1(1), xE1(nE1), xE2(1), xE2(nE2)
write(*,"('Eutetico: T_2(x0) = ',F8.2,' K   mu = ',ES10.3,' m/(s K^2)   dTn = ',F6.2,' K')") &
      T_seg(x0_1, x0_2), mu_eut, dTn_eut
end subroutine ler_eutetico


subroutine eutetico_passo
use variaveis
implicit none
double precision :: qP, qE, qW, qN, qS, fi, hh, x1, x2, dTe, vv, lap, gx, gy, gm, gmin
double precision :: nE, nW, nN, nS, divn, rhs, pnew
integer :: ii, jj

gmin = 1.d-3/dx
!$omp parallel do default(shared) schedule(dynamic,4) &
!$omp private(ii,jj,qP,qE,qW,qN,qS,fi,hh,x1,x2,dTe,vv,lap,gx,gy,gm,nE,nW,nN,nS,divn,rhs,pnew)
do jj = 2, ny-1
  do ii = 2, nx-1
    qP = psi_old(ii,jj)
    qE = psi_old(ii+1,jj) ; qW = psi_old(ii-1,jj)
    qN = psi_old(ii,jj+1) ; qS = psi_old(ii,jj-1)
    fi = max(0.d0, min(1.d0, phase_field_new(ii,jj)))
    hh = h_de(fi)
    x1 = cl_ter(conc_soluto_new(ii,jj), hh, 1)
    x2 = cl_ter(conc2_new(ii,jj), hh, 2)
    dTe = T_seg(x1, x2) - (TP + G_z*dble(jj-1)*dy)
    vv = 0.d0
    if (dTe > 0.d0) vv = min(Vmax_eut, mu_eut*dTe*dTe)

    lap = (qE-2.d0*qP+qW)/(dx*dx) + (qN-2.d0*qP+qS)/(dy*dy)
    ! div(grad psi/|grad psi|) com gradientes nas faces (componente transversal pelos cantos)
    gx = (qE-qP)/dx
    gy = (psi_old(ii,jj+1)-psi_old(ii,jj-1)+psi_old(ii+1,jj+1)-psi_old(ii+1,jj-1))/(4.d0*dy)
    gm = sqrt(gx*gx+gy*gy) ; nE = 0.d0 ; if (gm > gmin) nE = gx/gm
    gx = (qP-qW)/dx
    gy = (psi_old(ii,jj+1)-psi_old(ii,jj-1)+psi_old(ii-1,jj+1)-psi_old(ii-1,jj-1))/(4.d0*dy)
    gm = sqrt(gx*gx+gy*gy) ; nW = 0.d0 ; if (gm > gmin) nW = gx/gm
    gy = (qN-qP)/dy
    gx = (psi_old(ii+1,jj)-psi_old(ii-1,jj)+psi_old(ii+1,jj+1)-psi_old(ii-1,jj+1))/(4.d0*dx)
    gm = sqrt(gx*gx+gy*gy) ; nN = 0.d0 ; if (gm > gmin) nN = gy/gm
    gy = (qP-qS)/dy
    gx = (psi_old(ii+1,jj)-psi_old(ii-1,jj)+psi_old(ii+1,jj-1)-psi_old(ii-1,jj-1))/(4.d0*dx)
    gm = sqrt(gx*gx+gy*gy) ; nS = 0.d0 ; if (gm > gmin) nS = gy/gm
    divn = (nE-nW)/dx + (nN-nS)/dy
    gx = (qE-qW)/(2.d0*dx) ; gy = (qN-qS)/(2.d0*dy)
    gm = sqrt(gx*gx+gy*gy)
    if (gm <= gmin) divn = 0.d0

    rhs = vv*qP*(1.d0-qP)/del_eut &
        + Gam_eut*(lap - qP*(1.d0-qP)*(1.d0-2.d0*qP)/(del_eut*del_eut) - gm*divn)
    pnew = qP + DELTA_T*(1.d0-fi)*rhs
    if (dTe >= dTn_eut .and. fi < 0.5d0) pnew = 1.d0       ! nucleacao
    psi_new(ii,jj) = max(0.d0, min(1.d0, pnew))
  end do
end do
!$omp end parallel do
psi_new(1,:)  = psi_new(2,:)
psi_new(nx,:) = psi_new(nx-1,:)
psi_new(:,1)  = psi_new(:,2)
psi_new(:,ny) = psi_new(:,ny-1)
psi_old = psi_new
end subroutine eutetico_passo


! Fracao eutetica media do interior: media de (1 - h(phi)) psi.
double precision function fracao_eutetica()
use variaveis
implicit none
integer :: ii, jj
fracao_eutetica = 0.d0
do jj = 2, ny-1
  do ii = 2, nx-1
    fracao_eutetica = fracao_eutetica + (1.d0-h_de(phase_field_new(ii,jj)))*psi_old(ii,jj)
  end do
end do
fracao_eutetica = fracao_eutetica/dble((nx-2)*(ny-2))
end function fracao_eutetica
