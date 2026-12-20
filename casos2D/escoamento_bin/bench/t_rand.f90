program t
real :: r; double precision :: s; integer :: k; integer(8) :: c1,c2,cr
s=0; call system_clock(c1,cr)
do k=1,3000000
  call random_number(r); s=s+r
end do
call system_clock(c2); print *, 'random_number escalar: ns/chamada', dble(c2-c1)/cr/3d6*1d9, s
end program
