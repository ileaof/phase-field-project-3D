subroutine equacao_campo_fase
use variaveis
implicit none
logical :: jac
jac = (paralelo == 1)



	 phase_field_new=phase_field_old


     !av = 50+0.2d-02*delta_T*IT


Do N=1,2

IF (N==1) THEN
D1 = 0.60*nx
!==============nucleo setado=========================================================================
!!phase_field_old(0.60*nx,0.60*ny)  =    +1.d0
!!conc_soluto_old(0.60*nx,0.60*ny)  =    Ke*C0
!call random(ran_0)
!!TETA_0(D1-TX:D1+TX,D1-TX:D1+TX,1)               =    0.D0   !ran_0  
END IF

IF (N==2) THEN
D2=0.30*nx
!==============nucleo setado=========================================================================
!!phase_field_old(0.30*nx,0.30*ny)  =    +1.d0
!!conc_soluto_old(0.30*nx,0.30*ny)  =    Ke*C0
!call random(ran_0)
!!TETA_0(D2-TX:D2+TX,D2-TX:D2+TX,2)               =    0.785398163d0  ! ran_0  
END IF


if (jac) then
  ! paralelo = 1: varredura de Jacobi (le phase_field_old, escreve phase_field_new) com OpenMP
  !$omp parallel do default(shared) schedule(dynamic,4) &
  !$omp private(i,j,PP,PN,PS,PE,PW,PNW,PSW,PNE,PSE,PPNEW,small) &
  !$omp private(PHIy_E,PHIx_E,TETA_E,EPSLON_E_LINHA,EPSLON_E,PHIy_W,PHIx_W,TETA_W,EPSLON_W_LINHA,EPSLON_W) &
  !$omp private(PHIy_N,PHIx_N,TETA_N,EPSLON_N_LINHA,EPSLON_N,PHIy_S,PHIx_S,TETA_S,EPSLON_S_LINHA,EPSLON_S) &
  !$omp private(AA,BB,CC,DD,EE,FF,g_linha,h_linha,CPP,h,CLP,CSP,Cs_eq,Cl_eq,GG,ran,ruidos)
  Do J=3, Ny-2
   Do I=3, nx-2
     include 'fase_body.inc'
   end do
  end do
  !$omp end parallel do
  phase_field_old(3:nx-2,3:ny-2) = phase_field_new(3:nx-2,3:ny-2)
else
  Do J=3, Ny-2
   Do I=3, nx-2
     include 'fase_body.inc'
   end do
  end do
end if
 end do

!=========  Decoração do Contorno Incluído no Cálculo ==============================
	 Phase_Field_new(1:NX,1)   = Phase_Field_new(1:NX,2)
	 Phase_Field_new(1:NX,2)   = Phase_Field_new(1:NX,3)

	 Phase_Field_new(1:NX,ny)  = Phase_Field_new(1:NX,ny-1)
	 Phase_Field_new(1:NX,ny-1)  = Phase_Field_new(1:NX,ny-2)

	 Phase_Field_new(1,1:NY)   = Phase_Field_new(2,1:NY)
	 Phase_Field_new(2,1:NY)   = Phase_Field_new(3,1:NY)

     Phase_Field_new(nx,1:NY)  = Phase_Field_new(nx-1,1:NY)
     Phase_Field_new(nx-1,1:NY)  = Phase_Field_new(nx-2,1:NY)

!==================================================================================================

write(*,4635) phase_field_old(nx/2,10),tp, phase_field_old(nx/2,100)                             !0.30*ny+TX),0.30*nx-TX,0.30*nx+TX,0.30*ny-TX,0.30*ny+TX
                             !0.30*ny+TX),0.30*nx-TX,0.30*nx+TX,0.30*ny-TX,0.30*ny+TX
!TETA_0(nx/2,ny/2,1),TETA_0(nx/2,ny/2,2),TX,0.70*nx+TX           !ABS(DPP(0.70*nx,0.75*ny)),av  !M0*E0*E0                        !,TETA_1,TETA_2, TETA_3

! ,T0-Tp,DELTA_T*IT    !       GG   
!DELTA_T*IT 
4635  FORMAT(9(1X,e14.4))


end subroutine  equacao_campo_fase