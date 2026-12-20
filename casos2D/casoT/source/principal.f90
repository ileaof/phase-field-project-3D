Program  principal

use variaveis

implicit none
integer :: nsem, isem
integer, allocatable :: semente(:)

! casoE: semente fixa do random_number -> ruido reprodutivel (o gfortran sorteia uma
! semente diferente a cada execucao, o que impede comparar runs entre si)
call random_seed(size=nsem)
allocate(semente(nsem))
semente = [(1234567 + 7919*isem, isem = 1, nsem)]
call random_seed(put=semente)

call entrada
call W0_E0
if (ternario == 1) call auxiliar_ternario   ! casoT: M0 fixo, como no 3D


time=0.d0
TP = T0
if (energia >= 1) then
  dTdt_en = -19.84d0
  hm_ant = media_h()
  open(78, file='energia.txt', status='replace', action='write')
  write(78,'(A)') '# it  t(s)  T(K)  <h>  (balanco global: cp dT = -cp*19.84*dt + L d<h>)'
  write(78,'(I10,1X,ES14.6,1X,F12.5,1X,ES14.6)') 0, 0.d0, TP, hm_ant
  close(78)
end if

Do it=1, it_max


            time=delta_T+time

            if (energia == 0) call temperatura   ! casoE: campo T nao usado pela fase
            !!call Calc_Temperature  ! Estava comentada
            !!TNEW = T_

            if (energia >= 1) then
              ! casoE: balanco global de energia (T uniforme no dominio)
              hm_novo = media_h()
              cp_m    = Cp_l + (Cp_s - Cp_l)*hm_novo
              if (energia == 1 .or. tau_T <= 0.d0) then
                TP = TP - 19.84d0*DELTA_T + delta_H*(hm_novo - hm_ant)/cp_m
              else
                ! onda: solucao exata no passo com fonte constante (estavel para qualquer tau)
                F_en    = -19.84d0 + delta_H*(hm_novo - hm_ant)/(cp_m*DELTA_T)
                e_en    = exp(-DELTA_T/tau_T)
                TP      = TP + F_en*DELTA_T + (dTdt_en - F_en)*tau_T*(1.d0 - e_en)
                dTdt_en = F_en + (dTdt_en - F_en)*e_en
              end if
              hm_ant  = hm_novo
              if (mod(IT,100) == 0) then
                open(78, file='energia.txt', status='old', position='append', action='write')
                write(78,'(I10,1X,ES14.6,1X,F12.5,1X,ES14.6)') IT, time, TP, hm_novo
                close(78)
              end if
            else
            TP = T0 - taxa_resfr*DELTA_T*IT   ! casoT: taxa da entrada (19,84 K/s no original)
            end if

            !========================================================================================
            !DIF_CONC=ABS(C_NEW-C0)
            !nyf=ny
            !IF(DIF_CONC>=1.D-02) THEN
            !NYF=NY+1
            !NY=NYF
            !END IF

            !WRITE(*,*)NYF,DIF_CONC

            !========================================================================================


            !IF (DELTA_T*it>=16.2D-02) THEN     !  7.920D-02) THEN
            !WRITE(*,*)'FIM DOS CALCULOS'
            !STOP
            !END IF


            call equacao_campo_fase

            if (ternario == 1) then
              call concentracao_ternario
            else
            call concentracao_soluto
            end if
            
            !Test of local equilibrium statement
            DO I = 2, NX-1
                DO J = 2, NY-1
                   if (conc_soluto_new(I,J).GT. C0) then
                             if (phase_field_new(I,J) .LT. 0.9d0) then
                                   TNEW(I,J) = Tm - Me*conc_soluto_new(I,J) 
                             endif
                   endif
                END DO
            END DO

            !IF(1.0d+13>=IT>=1) THEN
            if (ternario /= 1) call auxiliar
            !END IF


            if(E_R >= WriteFileD_timeCounter) then

            E_R = 0

                      WRITE(*,2000)
                      WRITE(*,2010)
                      WRITE(*,2000)
                      WRITE(*,2000)
                      WRITE(*,2020) IT
                      WRITE(*,2030) time
                      WRITE(*,2040) stoptime
                      WRITE(*,2050) WriteFileD_timeCounter*Delta_T
 !                     WRITE(*,*)'ESCREVENDO OS RESULTADOS ','  ','TETA_0====',ran_0,'  ','TETA_1====',ran_1 
 !                     WRITE(*,*)'ESCREVENDO OS RESULTADOS ','  ','TETA_2====',ran_2,'  ','TETA_3====',ran_3 
                      WRITE(*,2000)
            call saida
            end if
            e_r = e_r + 1



            phase_field_old = phase_field_new
            TNEW   = TOLD
            conc_soluto_old = conc_soluto_new
            

            !if(IT>= 8000) then
            !go to 100
            !end if

            if ((time .GE. (stoptime)).AND.(stoptime .NE. 0.d0)) then
                      write(*,1000) stoptime
                      WRITE(*,2000)
                      WRITE(*,2010)
                      WRITE(*,2000)
                      WRITE(*,2000)
                      WRITE(*,2020) IT
                      WRITE(*,2030) time
                      WRITE(*,2040) stoptime
                      WRITE(*,2050) WriteFileD_timeCounter*Delta_T
 !                     WRITE(*,*)'ESCREVENDO OS RESULTADOS ','  ','TETA_0====',ran_0,'  ','TETA_1====',ran_1 
 !                     WRITE(*,*)'ESCREVENDO OS RESULTADOS ','  ','TETA_2====',ran_2,'  ','TETA_3====',ran_3 
                      WRITE(*,2000)
                      if(E_R < WriteFileD_timeCounter ) call saida
                      exit
             endif
                
            


end do

!! 100 call saida   ! última saida repetida by ileao ! must be included a Delta_T on the stoptime eq. above

!============== liberando os vetores da memória alocada =====================

deallocate(phase_field_old,phase_field_new, TETA_0)
deallocate(xc,yc,DPP,TOLD,TNEW)
deallocate(conc_soluto_new, conc_soluto_old)
deallocate( T_ )

!=============================================================================
1000  format (//,5X,'Program terminated by stop time condition = ',f14.7,' s',/)
2000  format ('=====================================================')
2010  format ('=============  ESCREVENDO RESULTADOS  ===============')
2015  format ('Parada por criterio de tempo total < tempo de escrita')
2020  format ('IT==> ', I8,' iteracoes')
2030  format ('Tempo total simulado ==> ',d12.4,' s')
2040  format ('Tempo de parada (stoptime) ==> ', d12.4,' s')
2050  format ('Intervalo de escrita em arquivo  ==> ', d12.4,' s')

contains

! casoE: fracao solida media <h(phi)> (h cubico, como no 2D original) no interior
double precision function media_h()
  double precision :: s, q
  integer :: ii, jj
  s = 0.d0
  do jj = 2, ny-1
    do ii = 2, nx-1
      q = phase_field_old(ii,jj)
      s = s + q*q*(3.d0 - 2.d0*q)
    end do
  end do
  media_h = s / dble((nx-2)*(ny-2))
end function media_h

end program  principal