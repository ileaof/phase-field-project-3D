program teste_stokes
! Testes isolados do modulo escoamento (sem campo de fase). FORMULACAO_ESCOAMENTO.md, secao 6/8.
!  A) fenda alta, T linear em x, g = -g e_y: perfil analitico cubico (sinal e magnitude do empuxo termico)
!  B) idem com Cu (beta_Cu < 0): o lado rico em Cu deve descer
!  C) amortecimento: solido difuso junto a parede esquerda; no liquido, o perfil deve seguir a solucao
!     analitica com parede em phi = 0,5 (calibracao de H para W = 2, 4, 8 dx)
!  D) estratificacao estavel (densidade so varia ao longo de g): q deve ser ~0
!  E) desempenho em 1200 x 800 (iteracoes de CG e tempo por passo)
use escoamento
use omp_lib
implicit none
double precision, parameter :: g = 9.81d0, betaT = 1.17d-4, betaCu = -0.90d0, dx = 1.5d-7
integer :: nx, ny, k, i, j, iw, ih
character(len=8) :: quais
double precision :: L, A, erro, umax, xi, x, xint, Ll, t0, Hs(5), Ws(3), x0ef, erro2

call get_command_argument(1, quais); if (len_trim(quais) == 0) quais = 'abcde'
! ---------------- A e B ----------------
if (index(quais,'a') > 0) then
nx = 40; ny = 400; L = nx*dx
do k = 1, 2
  call esc_inicia(nx, ny, dx, dx)
  e_gx = 0.d0; e_gy = -g; e_dtf = 1.d-3; e_tol = 1.d-10; e_atol = 1.d-16
  do j = 1, ny
    do i = 1, nx
      xi = (i - 0.5d0)/nx
      if (k == 1) then
        drho(i,j) = -betaT*1.d0*(xi - 0.5d0)            ! dT = 1 K de um lado ao outro
      else
        drho(i,j) = -betaCu*0.01d0*(xi - 0.5d0)         ! dw_Cu = 0,01 de um lado ao outro
      end if
    end do
  end do
  !$omp target update to(drho)
  do i = 1, 6
    call esc_passo()
  end do
  !$omp target update from(qx, qy)
  if (k == 1) then
    A = g*betaT*1.d0*L*L/e_nu
  else
    A = g*betaCu*0.01d0*L*L/e_nu
  end if
  call compara_fenda(0.d0, L, A, erro, umax)
  write(*,'(A,A,ES11.3,A,ES11.3,A,F8.4,A,3I6)') trim(merge('A (termico)', 'B (solutal)', k == 1)), &
       '  q_y max = ', umax, ' m/s  analitico ', abs(A)*0.0080188d0, '  erro rel = ', erro, '  CG:', e_itcg(1:3)
  write(*,'(A,ES11.3,A,ES11.3)') '   q_y(xi=0,25) = ', qy(nx/4+1, ny/2) , '  analitico = ', -A*f3(((nx/4+1) - 0.5d0)/nx)
  call esc_termina()
end do

end if
! ---------------- C: amortecimento ----------------
if (index(quais,'c') > 0) then
Hs = [15.d0, 22.d0, 30.d0, 45.d0, 70.d0]; Ws = [4.d0, 8.d0, 11.d0]
nx = 140; ny = 400; L = nx*dx; xint = 40.d0*dx; Ll = L - xint
write(*,'(/,A)') 'C (amortecimento): erro rel. no liquido contra a fenda analitica [x_int, L], x_int = 40 dx'
do iw = 1, 3
  do ih = 1, 5
    call esc_inicia(nx, ny, dx, dx)
    e_gx = 0.d0; e_gy = -g; e_dtf = 1.d-3; e_tol = 1.d-10; e_atol = 1.d-16; e_H = Hs(ih); e_W = Ws(iw)*dx
    do j = 1, ny
      do i = 1, nx
        x = (i - 0.5d0)*dx
        phis(i,j) = 0.5d0*(1.d0 - tanh(2.d0*(x - xint)/e_W))
        drho(i,j) = -betaT*1.d0*((x - xint)/Ll - 0.5d0)
      end do
    end do
    !$omp target update to(phis, drho)
    do i = 1, 6
      call esc_passo()
    end do
    !$omp target update from(qx, qy)
    A = g*betaT*1.d0*Ll*Ll/e_nu
    call compara_fenda(xint, L, A, erro, umax)
    call parede_efetiva(xint, L, x0ef, erro2)
    write(*,'(A,F4.1,A,F8.3,A,F8.4,A,F7.3,A,F7.4,A,ES10.2)') '  W = ', Ws(iw), ' dx  H = ', Hs(ih), '  erro rel = ', erro, &
         '  parede efetiva (x0-x_int)/W = ', (x0ef - xint)/e_W, ' (erro do ajuste ', erro2, ')  |q| solido = ', solido_max()
    call esc_termina()
  end do
end do

end if
! ---------------- D: estratificacao estavel ----------------
if (index(quais,'d') > 0) then
nx = 80; ny = 200
call esc_inicia(nx, ny, dx, dx)
e_gx = 0.d0; e_gy = -g; e_dtf = 1.d-3; e_tol = 1.d-12
do j = 1, ny
  do i = 1, nx
    drho(i,j) = -betaCu*0.02d0*(1.d0 - (j - 0.5d0)/ny)     ! mais Cu embaixo (mais denso embaixo)
  end do
end do
!$omp target update to(drho)
do i = 1, 6
  call esc_passo()
end do
!$omp target update from(qx, qy)
A = g*abs(betaCu)*0.02d0*(nx*dx)**2/e_nu
write(*,'(/,A,ES10.2,A,ES10.2,A)') 'D (estratificacao estavel): max |q| = ', max(maxval(abs(qx)), maxval(abs(qy))), &
     ' m/s  (escala g*beta*dw*L^2/nu = ', A, ' m/s)'
call esc_termina()

end if
! ---------------- E: desempenho ----------------
if (index(quais,'e') > 0) then
nx = 1200; ny = 800
call esc_inicia(nx, ny, dx, dx)
e_gx = -g; e_gy = 0.d0; e_dtf = 1.5d-5; e_tol = 1.d-6; e_H = 2.757d0; e_W = 4.d0*dx
do j = 1, ny
  do i = 1, nx
    phis(i,j) = 0.5d0*(1.d0 - tanh(2.d0*((j - 1)*dx - 20.d-6 - 3.d-6*sin(2.d0*3.14159d0*i/80.d0))/e_W))
    drho(i,j) = -betaCu*0.02d0*exp(-max(0.d0, (j - 1)*dx - 20.d-6)/15.d-6)
  end do
end do
!$omp target update to(phis, drho)
write(*,'(/,A)') 'E (1200 x 800, dtf = 1,5e-5 s): iteracoes de CG (qx, qy, p) e tempo por passo'
do k = 1, 12
  if (k == 7)  then; e_ncoarse = 4; e_nu1 = 2; write(*,*) ' ncoarse = 4, nu1 = 2'; end if
  if (k == 9)  then; e_ncoarse = 4; e_nu1 = 1; write(*,*) ' ncoarse = 4, nu1 = 1'; end if
  if (k == 11) then; e_ncoarse = 1; e_nu1 = 1; write(*,*) ' ncoarse = 1, nu1 = 1'; end if
  t0 = omp_get_wtime()
  call esc_passo()
  write(*,'(A,I2,A,4I6,A,F9.1,A)') '  passo ', k, '  CG (qx,qy,p,pb):', e_itcg, '   ', 1.d3*(omp_get_wtime() - t0), ' ms'
end do
call esc_termina()
end if

contains

  double precision function f3(xi)
    double precision, intent(in) :: xi
    f3 = (xi - 0.5d0)**3/6.d0 - xi/24.d0 + 1.d0/48.d0
  end function f3

  ! compara q_y na meia altura com a fenda analitica entre x0 e x1 (so nas celulas dentro da fenda,
  ! afastadas 2 W da interface quando x0 > 0); erro = max|q - qa| / max|qa|
  subroutine compara_fenda(x0, x1, A, erro, umax)
    double precision, intent(in) :: x0, x1, A
    double precision, intent(out) :: erro, umax
    double precision :: xc, qa, emax, qamax, xmin
    integer :: ii, jm
    jm = ny/2; emax = 0.d0; qamax = 0.d0; umax = 0.d0
    xmin = x0; if (x0 > 0.d0) xmin = x0 + 2.d0*e_W
    do ii = 1, nx
      xc = (ii - 0.5d0)*dx
      if (xc < xmin) cycle
      qa = -A*f3((xc - x0)/(x1 - x0))
      emax = max(emax, abs(qy(ii,jm) - qa)); qamax = max(qamax, abs(qa)); umax = max(umax, abs(qy(ii,jm)))
    end do
    erro = emax/max(qamax, 1.d-300)
  end subroutine compara_fenda

  ! posicao efetiva da parede: ajusta a fenda analitica [x0, L] (forcamento linear em (x - xint)/Ll, como no teste)
  ! ao perfil q_y(x) na meia altura, nas celulas com phi < 0,05; varre x0
  subroutine parede_efetiva(xint, x1, x0ef, emin)
    double precision, intent(in) :: xint, x1
    double precision, intent(out) :: x0ef, emin
    double precision :: x0, xc, qa, e, m, Lw, A0
    integer :: ii, kk, jm
    jm = ny/2; emin = huge(1.d0); x0ef = xint
    do kk = -400, 400
      x0 = xint + kk*0.01d0*e_W
      Lw = x1 - x0
      e = 0.d0; m = 0.d0
      do ii = 1, nx
        xc = (ii - 0.5d0)*dx
        if (phis(ii,jm) > 0.05d0 .or. xc <= x0) cycle
        ! forcamento f = g*beta*dT*(xi_t - 1/2), xi_t = (x - xint)/Ll: na fenda [x0, x1] = linear + constante;
        ! solucao de u'' = -F/nu com u(x0) = u(x1) = 0 e fluxo nulo (a constante e equilibrada pela pressao)
        A0 = g*betaT*1.d0/e_nu/Ll
        qa = -A0*Lw**3*f3((xc - x0)/Lw)
        e = e + (qy(ii,jm) - qa)**2; m = m + qa**2
      end do
      e = sqrt(e/max(m, 1.d-300))
      if (e < emin) then; emin = e; x0ef = x0; end if
    end do
  end subroutine parede_efetiva

  double precision function solido_max()
    integer :: ii, jj
    solido_max = 0.d0
    do jj = 1, ny-1
      do ii = 1, nx
        if (phis(ii,jj) > 0.95d0) solido_max = max(solido_max, abs(qy(ii,jj)))
      end do
    end do
  end function solido_max

end program teste_stokes
