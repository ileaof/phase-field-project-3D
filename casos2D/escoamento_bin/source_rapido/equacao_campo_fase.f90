module anis_mod
! versao rapida (etapa A): anisotropia sem atan/sin/cos por face.
! Com theta = atan(gy/(gx+small)), para ANI = 4:
!   cos(4 theta) = (gx^4 - 6 gx^2 gy^2 + gy^4)/r^4,  sin(4 theta) = 4 gx gy (gx^2 - gy^2)/r^4,  r^2 = gx^2 + gy^2
! e cos/sin(4(theta - theta0)) pelas formulas de soma, com cos/sin(4 theta0) tabelados uma vez.
! Para ANI diferente de 4 usa as funcoes trigonometricas como no original.
implicit none
double precision, allocatable :: cA0(:,:,:), sA0(:,:,:)
contains
  subroutine face(gx, gy, c0, s0, E0, DE, ANI, small, eps, epsl)
    double precision, intent(in)  :: gx, gy, c0, s0, E0, DE, ANI, small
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
    ! cos(A-B) = cA cB + sA sB ; sin(A-B) = sA cB - cA sB
    eps  =  E0*(1.d0 + DE*(c4*c0 + s4*s0))
    epsl = -E0*DE*ANI*(s4*c0 - c4*s0)
  end subroutine face
end module anis_mod

subroutine equacao_campo_fase
use variaveis
use anis_mod
implicit none
double precision :: cq, sq, idx2, idy2, i4xy, MdT, HL, CSeq1, CLeq1, AN

if (.not. allocated(cA0)) then
   allocate(cA0(nx,ny,2), sA0(nx,ny,2))
   cA0 = dcos(ANI*TETA_0); sA0 = dsin(ANI*TETA_0)
end if

phase_field_new = phase_field_old
small = 1.d-23
idx2 = 1.d0/(dx*dx); idy2 = 1.d0/(dy*dy); i4xy = 0.25d0/(dx*dy); MdT = M0*DELTA_T
AN = ANI

! constantes do passo (TP e uniforme)
Cs_eq = ((Tm-TP)*Ke)/ Me
Cl_eq = (Tm-TP)/ Me
CSeq1 = 1.d0 - Cs_eq; CLeq1 = 1.d0 - Cl_eq
HL = R*TP/Vm

Do N=1,2
Do J=3, Ny-2
 Do I=3, nx-2
   ! ordem de varredura e atualizacao no lugar identicas ao original
   PP = phase_field_old(i,j)
   PN = phase_field_old(i,j+1); PS = phase_field_old(i,j-1)
   PE = phase_field_old(i+1,j); PW = phase_field_old(i-1,j)
   PNW = phase_field_old(i-1,j+1); PSW = phase_field_old(i-1,j-1)
   PNE = phase_field_old(i+1,j+1); PSE = phase_field_old(i+1,j-1)
   cq = cA0(i,j,N); sq = sA0(i,j,N)

   call face((phase_field_old(i+2,j)-PP)*0.5d0/dx, (PNE-PSE)*0.5d0/dy, cq, sq, E0, DELTA_EPSLON, AN, small, EPSLON_E, EPSLON_E_LINHA)
   call face((PP-phase_field_old(i-2,j))*0.5d0/dx, (PNW-PSW)*0.5d0/dy, cq, sq, E0, DELTA_EPSLON, AN, small, EPSLON_W, EPSLON_W_LINHA)
   call face((PNE-PNW)*0.5d0/dx, (phase_field_old(i,j+2)-PP)*0.5d0/dy, cq, sq, E0, DELTA_EPSLON, AN, small, EPSLON_N, EPSLON_N_LINHA)
   call face((PSE-PSW)*0.5d0/dx, (PP-phase_field_old(i,j-2))*0.5d0/dy, cq, sq, E0, DELTA_EPSLON, AN, small, EPSLON_S, EPSLON_S_LINHA)

   AA = i4xy*(PNE*(EPSLON_N*EPSLON_N_LINHA - EPSLON_E*EPSLON_E_LINHA)+ &
              PSE*(EPSLON_E*EPSLON_E_LINHA - EPSLON_S*EPSLON_S_LINHA)+ &
              PNW*(EPSLON_W*EPSLON_W_LINHA - EPSLON_N*EPSLON_N_LINHA)+ &
              PSW*(EPSLON_S*EPSLON_S_LINHA - EPSLON_W*EPSLON_W_LINHA))
   BB = PN*(i4xy*(EPSLON_W*EPSLON_W_LINHA-EPSLON_E*EPSLON_E_LINHA) + EPSLON_N*EPSLON_N*idy2)
   CC = PS*(i4xy*(EPSLON_E*EPSLON_E_LINHA-EPSLON_W*EPSLON_W_LINHA) + EPSLON_S*EPSLON_S*idy2)
   DD = PE*(i4xy*(EPSLON_N*EPSLON_N_LINHA-EPSLON_S*EPSLON_S_LINHA) + EPSLON_E*EPSLON_E*idx2)
   EE = PW*(i4xy*(EPSLON_S*EPSLON_S_LINHA-EPSLON_N*EPSLON_N_LINHA) + EPSLON_W*EPSLON_W*idx2)
   FF = PP*(-idx2*(EPSLON_E*EPSLON_E+EPSLON_W*EPSLON_W) - idy2*(EPSLON_N*EPSLON_N+EPSLON_S*EPSLON_S) + 1.d0/MdT)

   g_linha = 2.d0*PP*(1.d0-PP)*(1.d0-PP) - 2.d0*PP*PP*(1.d0-PP)
   h_linha = 2.d0*PP*(3.d0-2.d0*PP) - 2.d0*PP*PP
   CPP = conc_soluto_old(i,j)
   h   = PP*PP*(3.d0-2.d0*PP)
   CLP = CPP/(Ke*h+(1.d0-h))
   CSP = Ke*CLP
   GG  = (-w0*g_linha) + HL*h_linha*Log(abs((CSeq1*(1.d0-CLP))/(CLeq1*(1.d0-CSP))))

   call random_number(ran)
   ruidos = ran*AAA*16.d0*(PP*PP)*(1.d0-PP)*(1.d0-PP)

   PPNEW = MdT*(AA+BB+CC+DD+EE+FF+GG) + ruidos
   DPP(i,j) = PPNEW - PP

   ! bloco TX mantido como no original (desloca o ponto de teste quando a fase chega nele)
   IF (ABS(phase_field_old(int(0.30*nx+TX),int(0.30*ny+TX)))>1.0D-06) TX = TX+20

   phase_field_new(i,j) = dmax1(0.d0,dmin1(1.d0,PPNEW))
   phase_field_old(i,j) = phase_field_new(i,j)
 end do
end do
end do

!=========  Decoracao do contorno (igual ao original) ==============================
Phase_Field_new(1:NX,1)    = Phase_Field_new(1:NX,2)
Phase_Field_new(1:NX,2)    = Phase_Field_new(1:NX,3)
Phase_Field_new(1:NX,ny)   = Phase_Field_new(1:NX,ny-1)
Phase_Field_new(1:NX,ny-1) = Phase_Field_new(1:NX,ny-2)
Phase_Field_new(1,1:NY)    = Phase_Field_new(2,1:NY)
Phase_Field_new(2,1:NY)    = Phase_Field_new(3,1:NY)
Phase_Field_new(nx,1:NY)   = Phase_Field_new(nx-1,1:NY)
Phase_Field_new(nx-1,1:NY) = Phase_Field_new(nx-2,1:NY)

if (mod(it,100) == 0) write(*,4635) phase_field_old(nx/2,10), tp, phase_field_old(nx/2,100)
4635  FORMAT(9(1X,e14.4))
end subroutine equacao_campo_fase
