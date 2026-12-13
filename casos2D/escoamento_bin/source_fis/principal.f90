Program  principal

use variaveis

implicit none

call entrada
call W0_E0


time=0.d0

Do it=1, it_max


            time=delta_T+time

            ! versao rapida: 'call temperatura' removido. O campo TOLD/TNEW nao entra em phi nem em c
            ! (a fase usa a temperatura uniforme TP e a saida grava TP); era so custo.
            !!call Calc_Temperature  ! Estava comentada
            !!TNEW = T_

            if (gradT > 0.d0) then
              TP = Tm - Me*C0     ! source_fis: T local vem de T(y,t) na fase; TP = liquidus so para M0 (auxiliar)
            else
              TP = T0 - 19.84d0*DELTA_T*IT          !0.005*DELTA_T*IT   !83.3333D0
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

            call concentracao_soluto
            
            ! versao paralela: o teste de equilibrio local (escrevia so TNEW, que nao e usado) foi retirado

            !IF(1.0d+13>=IT>=1) THEN
            call auxiliar

            ! source_fis: referencial movel (so com gradiente). A cada 100 passos acha a linha mais alta com phi > 0,5;
            ! se passar de 60% de ny, desce tudo para deixa-la em 40% e preenche o topo com liquido (phi = 0, c = C0).
            if (gradT > 0.d0 .and. mod(it,100) == 0) then
              block
                integer :: jt, s
                jt = 0
                do j = ny, 1, -1
                  if (any(phase_field_old(:,j) > 0.5d0)) then; jt = j; exit; end if
                end do
                if (jt > int(0.6*ny)) then
                  s = jt - int(0.4*ny)
                  phase_field_old(:,1:ny-s) = phase_field_old(:,1+s:ny); phase_field_old(:,ny-s+1:ny) = 0.d0
                  phase_field_new(:,1:ny-s) = phase_field_new(:,1+s:ny); phase_field_new(:,ny-s+1:ny) = 0.d0
                  conc_soluto_old(:,1:ny-s) = conc_soluto_old(:,1+s:ny); conc_soluto_old(:,ny-s+1:ny) = C0
                  conc_soluto_new(:,1:ny-s) = conc_soluto_new(:,1+s:ny); conc_soluto_new(:,ny-s+1:ny) = C0
                  yoff = yoff + s*dy; jdesl = jdesl + s
                  write(*,'(A,I8,A,I5,A,F10.3,A)') 'referencial movel: it ', it, ' desloca ', s, ' linhas; yoff = ', yoff*1d6, ' um'
                end if
              end block
            end if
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



            !$omp parallel do
            do j = 1, ny
              phase_field_old(:,j) = phase_field_new(:,j)
              conc_soluto_old(:,j) = conc_soluto_new(:,j)
            end do
            !$omp end parallel do
            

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

end program  principal