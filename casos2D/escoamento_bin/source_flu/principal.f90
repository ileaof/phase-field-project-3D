Program  principal
! source_gpu: mesmo laco do source_fis, com os campos residentes na GPU (OpenMP target).
!  - phi, c e os auxiliares do soluto sao mapeados uma vez; so voltam ao host para gravar a saida;
!  - o referencial movel (busca da frente e deslocamento) e feito na GPU;
!  - como no source_fis, o deslocamento atua nos campos "new" (que viram "old" no fim do passo).
use variaveis
use conc_mod
use fase_par, only: EP, EPL
use escoamento
use graos
use omp_lib
implicit none
double precision :: t_ini, t_fim, tq, tf(5)
integer :: nnx, nny

call entrada
call W0_E0

nnx = nx; nny = ny
if (any(TETA_0 /= TETA_0(1,1,1))) stop 'source_gpu: TETA_0 tem de ser uniforme'
allocate(G0(nx,ny), MU(nx,ny), HXf(nx,ny), HYf(nx,ny))
G0 = 0.d0; MU = 0.d0; HXf = 0.d0; HYf = 0.d0
allocate(EP(nx,ny), EPL(nx,ny)); EP = 0.d0; EPL = 0.d0
allocate(CLa(nx,ny)); CLa = 0.d0
!$omp target enter data map(to: phase_field_old, phase_field_new, conc_soluto_old, conc_soluto_new, G0, MU, HXf, HYf, EP, EPL, CLa)
! source_esc: escoamento nas celulas internas do campo de fase (celula (i,j) <-> (i-1,j-1) do escoamento);
! as paredes coincidem com as fronteiras de fluxo nulo do soluto. Alocado sempre (q = 0 se desligado).
call esc_inicia(nx-2, ny-2, dx, dy)
e_nu = esc_nu; e_H = esc_H; e_W = esc_W; e_gx = esc_gx; e_gy = esc_gy
e_dtf = esc_N*DELTA_T; e_tol = 1.d-6; e_ncoarse = 4; e_nu1 = 2
! source_flu: rotulos, orientacoes e sitios de nucleacao (sempre; sem nucleacao so ha a frente colunar)
call graos_inicia()
write(*,'(/,A,I0,/)') '### source_gpu: dispositivos OpenMP = ', omp_get_num_devices()

time = 0.d0
t_ini = omp_get_wtime(); tf = 0.d0
Do it = 1, it_max

  time = delta_T + time

  if (gradT > 0.d0) then
    TP = Tm - Me*C0     ! T local vem de T(y,t) na fase; TP = liquidus so para M0 (auxiliar)
  else
    TP = T0 - 19.84d0*DELTA_T*IT
  end if

  ! source_esc: escoamento a cada N passos (com os campos "old" do inicio do passo)
  ! source_flu: nucleacao, contatos dos graos, escoamento e movimento dos graos livres a cada N passos
  if ((esc_liga == 1 .or. nuc_liga == 1) .and. mod(it-1, esc_N) == 0) then
    tq = omp_get_wtime()
    if (nuc_liga == 1) call graos_nucleia()
    ! fragmentacao (pedacos soltos da rede colunar) a cada 10 passos do escoamento
    if (esc_liga == 1 .and. mod((it-1)/esc_N, 10) == 0) call graos_fragmenta()
    call graos_corpos()
    if (esc_liga == 1) then
      call atualiza_escoamento
      call graos_move()
    end if
    tf(5) = tf(5) + omp_get_wtime() - tq
  end if

  tq = omp_get_wtime()
  call equacao_campo_fase
  if (mod(it,10) == 0) call graos_rotula()
  tf(1) = tf(1) + omp_get_wtime() - tq; tq = omp_get_wtime()
  call concentracao_soluto
  tf(2) = tf(2) + omp_get_wtime() - tq; tq = omp_get_wtime()
  call auxiliar
  tf(3) = tf(3) + omp_get_wtime() - tq

  ! referencial movel (so com gradiente), a cada 100 passos, na GPU
  if (gradT > 0.d0 .and. mod(it,100) == 0) call desloca

  if (E_R >= WriteFileD_timeCounter) then
    E_R = 0
    !$omp target update from(phase_field_new, conc_soluto_new, qx, qy, gid)
    write(*,'(A,I9,A,ES12.4,A,F10.1,A)') 'saida: it ', IT, '  t = ', time, ' s  (', omp_get_wtime()-t_ini, ' s de parede)'
    call graos_resumo()
    if (esc_liga == 1) write(*,'(A,ES11.3,A,ES11.3,A,4I5)') '   escoamento: max|qx| = ', maxval(abs(qx)), &
        '  max|qy| = ', maxval(abs(qy)), ' m/s   CG (qx,qy,psi,pb) = ', e_itcg
    call saida
  end if
  e_r = e_r + 1

  tq = omp_get_wtime()
  call copia_old
  tf(4) = tf(4) + omp_get_wtime() - tq

  if ((time .GE. (stoptime)) .AND. (stoptime .NE. 0.d0)) then
    write(*,'(/,A,F14.7,A)') 'Parada por tempo = ', stoptime, ' s'
    if (E_R < WriteFileD_timeCounter) then
      !$omp target update from(phase_field_new, conc_soluto_new, qx, qy, gid)
      call saida
    end if
    exit
  end if
end do
t_fim = omp_get_wtime()
write(*,'(A,F12.2,A,I0,A,F10.3,A)') 'Tempo de parede: ', t_fim-t_ini, ' s para ', it, ' passos (', &
      1.d3*(t_fim-t_ini)/max(it,1), ' ms/passo)'
write(*,'(A,5F9.3)') 'ms/passo: fase, soluto, auxiliar, copia, escoamento = ', 1.d3*tf(1:5)/max(it,1)

!$omp target exit data map(delete: phase_field_old, phase_field_new, conc_soluto_old, conc_soluto_new, G0, MU, HXf, HYf, EP, EPL)

contains

  subroutine copia_old
    integer :: i, j
    !$omp target teams distribute parallel do collapse(2)
    do j = 1, nny
      do i = 1, nnx
        phase_field_old(i,j) = phase_field_new(i,j)
        conc_soluto_old(i,j) = conc_soluto_new(i,j)
      end do
    end do
  end subroutine copia_old

  subroutine atualiza_escoamento
    ! fracao de solido e (rho - rho0)/rho0 = -(beta_T (T - T_L) - ... ) nas celulas do escoamento, depois um passo.
    ! T: temperatura imposta T(y,t) (ou TP uniforme sem gradiente); composicao: c_l do KKS (h quintico),
    ! convertida de fracao molar para massica (Al-Cu).
    integer :: i, j
    double precision :: P, h, cl, w, T, w0, Tref, MCu, MAl, Kel, bT, bC, T0l, gTl, vTl, yofl, dyl, tl, TPl, bsl
    MCu = 63.546d0; MAl = 26.9815d0; bsl = nuc_bs
    Kel = Ke; bT = esc_bT; bC = esc_bC; T0l = T0; gTl = gradT; vTl = velT; yofl = yoff; dyl = dy
    tl = it*DELTA_T; TPl = TP
    Tref = Tm - Me*C0
    w0 = C0*MCu/(C0*MCu + (1.d0 - C0)*MAl)
    !$omp target teams distribute parallel do collapse(2) private(P, h, cl, w, T)
    do j = 2, nny-1
      do i = 2, nnx-1
        P = phase_field_old(i,j)
        h = P*P*P*(10.d0 - 15.d0*P + 6.d0*P*P)
        cl = conc_soluto_old(i,j)/(Kel*h + (1.d0 - h))
        ! (source_flu: ver abaixo; celulas de grao livre sao "fluido" pesado no dominio ficticio)
        w = cl*MCu/(cl*MCu + (1.d0 - cl)*MAl)
        if (gTl > 0.d0) then
          T = T0l + gTl*((j-1)*dyl + yofl - vTl*tl)
        else
          T = TPl
        end if
        if (livre(i,j) == 1) then
          phis(i-1,j-1) = 0.d0
          drho(i-1,j-1) = -(1.d0 - P)*(bT*(T - Tref) + bC*(w - w0)) + P*bsl
        else
          phis(i-1,j-1) = P
          drho(i-1,j-1) = -(bT*(T - Tref) + bC*(w - w0))
        end if
      end do
    end do
    call esc_passo()
  end subroutine atualiza_escoamento

  subroutine desloca
    ! acha a linha mais alta com phi > 0,5; se passar de 60% de ny, desce tudo para deixa-la em 40%
    ! e preenche o topo com liquido (phi = 0, c = C0). Usa G0 e MU como areas de trabalho.
    integer :: i, j, jt, s
    double precision :: c0l
    jt = 0
    !$omp target teams distribute parallel do collapse(2) reduction(max:jt) map(tofrom:jt)
    do j = 1, nny
      do i = 1, nnx
        if (phase_field_new(i,j) > 0.5d0) then   ! source_flu: so a rede colunar (graos livres nao contam)
          if (fixg(gid(i,j)) == 1) jt = max(jt, j)
        end if
      end do
    end do
    if (jt <= int(0.6*nny)) return
    s = jt - int(0.4*nny); c0l = C0
    !$omp target teams distribute parallel do collapse(2)
    do j = 1, nny
      do i = 1, nnx
        if (j <= nny-s) then
          G0(i,j) = phase_field_new(i,j+s); MU(i,j) = conc_soluto_new(i,j+s)
        else
          G0(i,j) = 0.d0; MU(i,j) = c0l
        end if
      end do
    end do
    !$omp target teams distribute parallel do collapse(2)
    do j = 1, nny
      do i = 1, nnx
        phase_field_new(i,j) = G0(i,j); conc_soluto_new(i,j) = MU(i,j)
      end do
    end do
    if (esc_liga == 1) call esc_desloca(s)
    call graos_desloca(s, jdesl)
    yoff = yoff + s*dy; jdesl = jdesl + s
    write(*,'(A,I8,A,I5,A,F10.3,A)') 'referencial movel: it ', it, ' desloca ', s, ' linhas; yoff = ', yoff*1d6, ' um'
  end subroutine desloca

end program principal
