program teste_hidro
! estratificacao estavel: max|q| ao longo dos passos (deve decair a ~0)
use escoamento
implicit none
integer :: nx, ny, i, j, k
double precision :: dx
dx = 1.5d-7; nx = 80; ny = 200
call esc_inicia(nx, ny, dx, dx)
e_gx = 0.d0; e_gy = -9.81d0; e_dtf = 1.d-3; e_tol = 1.d-12
do j = 1, ny
  do i = 1, nx
    drho(i,j) = 0.9d0*0.02d0*(1.d0 - (j - 0.5d0)/ny)
  end do
end do
!$omp target update to(drho)
do k = 1, 60
  call esc_passo()
  if (k <= 3 .or. mod(k,10) == 0) then
    !$omp target update from(qx, qy, pr)
    write(*,'(A,I3,A,ES10.2,A,ES10.2,A,3I6)') 'passo ', k, '  max|qx| = ', maxval(abs(qx)), '  max|qy| = ', maxval(abs(qy)), '  CG', e_itcg(1:3)
    flush(6)
  end if
end do
end program teste_hidro
