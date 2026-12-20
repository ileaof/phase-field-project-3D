!ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ
   Subroutine Saida !(JTime)
!ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ
   USE Variaveis
   use escoamento, only: qx, qy
   use graos, only: gid
   Implicit None 
   Integer :: JTime 
   Double Precision :: xp, yp, C1, C2, uu, vv
   CHARACTER (LEN=5)  :: tecform
   CHARACTER (LEN=100) :: OUTPUTFILENAME
   CHARACTER (LEN=52) :: Path_to_output
!==================================================================================================
  
!  Select Case (jTime) 
!	Case (1)   ! Arquivo para campos iniciais 
!		  OUTPUTFILENAME="saida_inicial.dat"
!	Case default
!		  OUTPUTFILENAME="saida.dat"
! End select 

  write (text,'(I6)') IT
  write (text2,'(f14.7)') time
  text3 = adjustl('saida_'//trim(text)//'_time_'//trim(text2)//'s'//'.dat')
!  Path_to_output = "/Users/ileao/Documents/Phase_field/Al-Cu/output/"
  Path_to_output = "output/"   ! source_fis: caminho Linux (o original usa ".\output\")
  OUTPUTFILENAME = adjustl(Path_to_output//trim(text3))
!  OPEN(UNIT=2,FILE= "saida2017.dat" ,STATUS="unknown")     !OUTPUTFILENAME,STATUS="unknown")
  OPEN(UNIT=2, FILE= OUTPUTFILENAME, STATUS="unknown")     !OUTPUTFILENAME,STATUS="unknown")
  tecform="POINT"
  WRITE(2,*)'TITLE="Phase Field"'
  WRITE(2,4535)
  WRITE(2,*)"ZONE"
  WRITE(2,10001)NX,NY,tecform
  IF(tecform == "POINT") THEN
    
    DO j=1,NY
      DO i=1,NX
          xp=MAX(i-1,0)*DX
          yp=MAX(j-1,0)*DY
          ! source_esc: velocidade superficial no centro da celula (U, V em m/s; zero nas celulas de borda)
          uu = 0.d0; vv = 0.d0
          if (esc_liga == 1 .and. i >= 2 .and. i <= NX-1 .and. j >= 2 .and. j <= NY-1) then
            uu = 0.5d0*(qx(i-1,j-1) + qx(i-2,j-1)); vv = 0.5d0*(qy(i-1,j-1) + qy(i-1,j-2))
          end if
          if (gradT > 0.d0) then   ! source_fis: grava a temperatura local T(y,t)
            WRITE(2,4635)Xp,  Yp, phase_field_new(I,J), T0 + gradT*(Yp + yoff - velT*IT*DELTA_T), Conc_Soluto_New(I,J), uu, vv, dble(gid(I,J))
          else
            WRITE(2,4635)Xp,  Yp, phase_field_new(I,J),TP,Conc_Soluto_New(I,J), uu, vv, dble(gid(I,J))
          end if
      END DO
    END DO
  END IF
  WRITE(2,*)"       "
  WRITE(2,*)"       "
  CLOSE(UNIT=2)
  4535   FORMAT('variables= "X","Y","PhaseField","Temp","Conc_Solute","U","V","Grao"')
  4635   FORMAT(8(1X,e14.7))
 
10001  FORMAT( 1X,'T=" " ,I=',i4,',J=',i4,',F=',a5)
!WRITE(*,*)
!WRITE(*,*)" +-----------------------------------------+"
!WRITE(*,*)" |   Tecplot files has been generated......|"
!WRITE(*,*)" +-----------------------------------------+"
!WRITE(*,*)


!==================================================================================================
   End Subroutine  Saida
!ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ
