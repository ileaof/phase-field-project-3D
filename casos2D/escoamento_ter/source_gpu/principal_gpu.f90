! ============================================================================
! principal_gpu.f90 -- escoamento_ter na GPU: mesmo passo do principal.f90 da CPU (T imposta,
! fase, solutos, eutetico, escoamento a cada esc_N passos), com os campos residentes na GPU.
! As linhas "energia" e o "teste de equilibrio local" (TNEW) do principal da CPU nao sao usados no
! ternario e ficaram de fora. A fase usa sempre o esquema de Jacobi (como paralelo = 1).
! ============================================================================
program principal_gpu
use variaveis
use escoamento
use kernels_gpu
use omp_lib
implicit none
double precision :: tk0, tk(5) = 0.d0, t_ini
double precision, external :: fracao_eutetica

call entrada
call W0_E0
if (ternario /= 1) stop 'source_gpu: so o ternario (ternario = 1)'
call auxiliar_ternario
if (esc_liga == 1) then
  call esc_inicia(nx-2, ny-2, dx, dy)
  e_nu = esc_nu; e_H = esc_H; e_W = esc_W; e_gx = esc_gx; e_gy = esc_gy; e_utopo = esc_U
  e_dtf = esc_N*DELTA_T; e_tol = 1.d-6; e_ncoarse = 4; e_nu1 = 2
end if
call kernels_inicia()
!$omp target enter data map(to: phase_field_old, phase_field_new, conc_soluto_old, conc_soluto_new, &
!$omp                           conc2_old, conc2_new, tmp_cl, tmp_cs, psi_old, psi_new, TETA_0)
!$omp target update to(nT1,nT2,nk1,nk2,xT1,yT1,xT2,yT2,xk1,yk1,xk2,yk2,Tshift,h_quintico)
!$omp target update to(nE1,nE2,xE1,xE2,TSi_tab,Tth_tab)
write(*,'(/,A,I0,A,I0,/)') '### source_gpu: dispositivos OpenMP = ', omp_get_num_devices(), '   eutetico = ', eutetico

time = 0.d0
TP = T0
t_ini = omp_get_wtime()
Do it = 1, it_max
  time = delta_T + time
  TP = T0 - taxa_resfr*DELTA_T*IT

  tk0 = omp_get_wtime()
  if (esc_liga == 1 .and. mod(it-1, esc_N) == 0) call escoamento_gpu()
  tk(1) = tk(1) + omp_get_wtime() - tk0 ; tk0 = omp_get_wtime()
  call fase_gpu()
  tk(2) = tk(2) + omp_get_wtime() - tk0 ; tk0 = omp_get_wtime()
  call solutos_gpu()
  tk(3) = tk(3) + omp_get_wtime() - tk0 ; tk0 = omp_get_wtime()
  if (eutetico == 1) call eutetico_gpu()
  tk(4) = tk(4) + omp_get_wtime() - tk0 ; tk0 = omp_get_wtime()

  if (E_R >= WriteFileD_timeCounter .or. ((time >= stoptime) .and. (stoptime /= 0.d0))) then
    E_R = 0
    !$omp target update from(phase_field_new, conc_soluto_new, conc2_new, psi_old)
    if (esc_liga == 1) then
      !$omp target update from(qx, qy)
      write(*,'(A,ES11.3,A,ES11.3,A)') '   escoamento: max|qx| = ', maxval(abs(qx)), '  max|qy| = ', maxval(abs(qy)), ' m/s'
    end if
    write(*,'(A,I9,A,ES12.4,A,F10.4,A,F10.1,A)') 'saida: it ', IT, '  t = ', time, ' s  TP = ', TP, ' K  (', &
          omp_get_wtime()-t_ini, ' s de parede)'
    if (eutetico == 1) write(*,'(A,F9.5)') '   fracao eutetica media = ', fracao_eutetica()
    call saida
  end if
  e_r = e_r + 1

  call copia_old_gpu()
  tk(5) = tk(5) + omp_get_wtime() - tk0

  if ((time >= stoptime) .and. (stoptime /= 0.d0)) then
    write(*,'(/,5X,A,F14.7,A)') 'Program terminated by stop time condition = ', stoptime, ' s'
    exit
  end if
end do
write(*,'(A,5F10.2)') 'tempos (s): escoamento, fase, soluto, eutetico, resto = ', tk
write(*,'(A,F10.1,A,I0,A)') 'parede: ', omp_get_wtime()-t_ini, ' s, ', it, ' passos'
end program principal_gpu
