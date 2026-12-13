program teste_dbg
! depuracao: fenda termica pequena, imprime iteracoes de CG por passo
use escoamento
implicit none
integer :: nx, ny, i, j, k
double precision :: dx, xi
dx = 1.5d-7; nx = 40; ny = 400
call esc_inicia(nx, ny, dx, dx)
e_gx = 0.d0; e_gy = -9.81d0; e_dtf = 1.d-3; e_tol = 1.d-10; e_maxit = 20000
do j = 1, ny
  do i = 1, nx
    xi = (i - 0.5d0)/nx
    drho(i,j) = -1.17d-4*(xi - 0.5d0)
  end do
end do
!$omp target update to(drho)
do k = 1, 5
  call esc_passo()
  !$omp target update from(qy)
  write(*,'(A,I3,A,3I7,A,ES12.4)') 'passo ', k, ' CG ', e_itcg, '  qy(10,200) = ', qy(10,200)
  flush(6)
end do
end program teste_dbg
