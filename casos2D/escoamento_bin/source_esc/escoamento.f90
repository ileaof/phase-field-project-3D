module escoamento
! Escoamento de Stokes-Brinkman transiente (inercia convectiva desprezada, Re << 1), 2D, malha deslocada (MAC),
! OpenMP target (GPU; com gfortran -fopenmp roda na CPU). Formulacao: FORMULACAO_ESCOAMENTO.md (secao 8).
!
!   (q^{n+1} - q^n)/dtf = -grad p + nu lap q^{n+1} - kd q^{n+1} + f,    div q = 0
!   q  = velocidade superficial (f_l * velocidade do liquido)      [m/s]
!   p  = pressao / rho0                                             [m2/s2]
!   kd = nu*H*phi^2/W^2  (amortecimento na interface difusa, phi = fracao de solido)
!   f  = f_l * drho * g   com drho = (rho - rho0)/rho0 = -(beta_T dT + beta_C dw)  (fornecido pelo chamador)
!
! Pressao do empuxo (parte hidrostatica), a cada passo:  lap pb = div f  (Neumann nas paredes; chute = pb anterior).
!   O preditor usa f - grad pb: num campo hidrostatico isto e zero e q = 0 exatamente (sem ele, a projecao
!   incremental deixava um escoamento espurio de ~4% que decaia ~1,5% por passo).
! Projecao incremental (pressao dinamica pr):
!   1) (1/dtf + kd) q* - nu lap q* = q^n/dtf + (f - grad pb) - grad pr^n   (Helmholtz, CG)
!   2) -div(b grad psi) = -div q*,  b = 1/(1/dtf + kd)                     (Poisson coef. variavel, CG)
!   3) q = q* - b grad psi ;  pr = pr + psi
! Contornos: paredes sem deslizamento nos 4 lados (normal = 0; tangencial por reflexao no fantasma).
!   Opcional: o topo desliza com velocidade e_utopo em x (escoamento macroscopico imposto; fantasma = 2U - q).
!
! Indices: celulas (i,j), i = 1..nx, j = 1..ny (centros = nos do campo de fase). Campos com halo (0:nx+1, 0:ny+1).
!   qx(i,j): face entre as celulas i e i+1 (i = 0..nx; 0 e nx sao paredes, ficam 0)
!   qy(i,j): face entre j e j+1 (j = 0..ny; 0 e ny sao paredes)
! Cada operador e um estencil simetrico de 5 pontos: (A x)(i,j) = dg x - cE(i) x(i+1) - cE(i-1) x(i-1)
!   - cN(j) x(j+1) - cN(j-1) x(j-1), com coeficientes nulos para vizinhos fora da faixa de incognitas.
!   Operadores: 1 = qx, 2 = qy, 3 = psi (b variavel), 4 = pb (b = 1). Coeficientes refeitos a cada passo.
! CG precondicionado (Jacobi) com 3 kernels por iteracao (produtos escalares fundidos).
implicit none
private
public :: esc_inicia, esc_passo, esc_termina, esc_desloca, qx, qy, pr, pb, phis, drho, &
          e_nu, e_H, e_W, e_dtf, e_gx, e_gy, e_tol, e_atol, e_maxit, e_dx, e_dy, e_nx, e_ny, e_itcg, &
          e_mg, e_nu1, e_ncoarse, e_utopo

double precision, allocatable :: qx(:,:), qy(:,:), pr(:,:), pb(:,:)   ! velocidade superficial, pressao dinamica e do empuxo
double precision, allocatable :: phis(:,:), drho(:,:)                 ! entradas (celulas): fracao de solido, (rho-rho0)/rho0
double precision, allocatable :: rhs(:,:), xs(:,:), rr(:,:), zz(:,:), dd(:,:), ad(:,:)   ! CG
double precision, allocatable :: kdc(:,:)                              ! kd nas celulas
double precision, allocatable :: dg(:,:,:), ce(:,:,:), cn(:,:,:), idg(:,:,:)   ! estencis dos 4 operadores
double precision :: e_nu = 5.417d-7, e_H = 2.757d0, e_W = 6.d-7, e_dtf = 1.d-5
double precision :: e_utopo = 0.d0  ! velocidade tangencial (x) da parede do topo: q fantasma = 2U - q
double precision :: e_atol = 0.d0   ! piso absoluto do residuo do CG
double precision :: e_gx = 0.d0, e_gy = -9.81d0, e_tol = 1.d-6, e_dx = 1.5d-7, e_dy = 1.5d-7
integer :: e_maxit = 20000, e_nx = 0, e_ny = 0
integer :: e_itcg(4) = 0                                               ! iteracoes do ultimo CG (qx, qy, psi, pb)
! multigrid (precondicionador): e_mg = 1 liga; e_nu1 = varreduras GS (V+P) antes e depois; e_ncoarse = no nivel grosso
integer, parameter :: MAXLEV = 16
integer :: e_mg = 1, e_nu1 = 2, e_ncoarse = 20
integer :: nlev = 1, ln1(MAXLEV), ln2(MAXLEV), loff(MAXLEV), mgtot = 0
double precision, allocatable :: mdg(:), mce(:), mcn(:), mx(:), mb(:), mr(:)

contains

subroutine esc_inicia(nx, ny, dx, dy)
  integer, intent(in) :: nx, ny
  double precision, intent(in) :: dx, dy
  e_nx = nx; e_ny = ny; e_dx = dx; e_dy = dy
  allocate(qx(0:nx+1,0:ny+1), qy(0:nx+1,0:ny+1), pr(0:nx+1,0:ny+1), pb(0:nx+1,0:ny+1))
  allocate(phis(0:nx+1,0:ny+1), drho(0:nx+1,0:ny+1), kdc(0:nx+1,0:ny+1))
  allocate(rhs(0:nx+1,0:ny+1), xs(0:nx+1,0:ny+1), rr(0:nx+1,0:ny+1), zz(0:nx+1,0:ny+1), dd(0:nx+1,0:ny+1), ad(0:nx+1,0:ny+1))
  allocate(dg(0:nx+1,0:ny+1,4), ce(0:nx+1,0:ny+1,4), cn(0:nx+1,0:ny+1,4), idg(0:nx+1,0:ny+1,4))
  qx = 0.d0; qy = 0.d0; pr = 0.d0; pb = 0.d0; phis = 0.d0; drho = 0.d0; kdc = 0.d0
  rhs = 0.d0; xs = 0.d0; rr = 0.d0; zz = 0.d0; dd = 0.d0; ad = 0.d0
  dg = 1.d0; ce = 0.d0; cn = 0.d0; idg = 0.d0
  !$omp target enter data map(to: qx, qy, pr, pb, phis, drho, kdc, rhs, xs, rr, zz, dd, ad, dg, ce, cn, idg)
  mgtot = mg_total(nx, ny)
  allocate(mdg(mgtot), mce(mgtot), mcn(mgtot), mx(mgtot), mb(mgtot), mr(mgtot))
  mdg = 1.d0; mce = 0.d0; mcn = 0.d0; mx = 0.d0; mb = 0.d0; mr = 0.d0
  !$omp target enter data map(to: mdg, mce, mcn, mx, mb, mr)
end subroutine esc_inicia

subroutine esc_termina()
  !$omp target exit data map(delete: qx, qy, pr, pb, phis, drho, kdc, rhs, xs, rr, zz, dd, ad, dg, ce, cn, idg)
  deallocate(qx, qy, pr, pb, phis, drho, kdc, rhs, xs, rr, zz, dd, ad, dg, ce, cn, idg)
  !$omp target exit data map(delete: mdg, mce, mcn, mx, mb, mr)
  deallocate(mdg, mce, mcn, mx, mb, mr)
end subroutine esc_termina

! faixa de incognitas de cada operador
subroutine faixa(op, i0, i1, j0, j1)
  integer, intent(in) :: op
  integer, intent(out) :: i0, i1, j0, j1
  select case (op)
  case (1); i0 = 1; i1 = e_nx-1; j0 = 1; j1 = e_ny
  case (2); i0 = 1; i1 = e_nx;   j0 = 1; j1 = e_ny-1
  case default; i0 = 1; i1 = e_nx; j0 = 1; j1 = e_ny
  end select
end subroutine faixa

! monta os estencis dos 4 operadores (depende de kd e dtf)
subroutine monta_estencis()
  integer :: i, j, nx, ny
  double precision :: cx, cy, idt, ddx2, ddy2, bE, bN, bW, bS, d
  nx = e_nx; ny = e_ny
  cx = e_nu/(e_dx*e_dx); cy = e_nu/(e_dy*e_dy); idt = 1.d0/e_dtf; ddx2 = e_dx*e_dx; ddy2 = e_dy*e_dy
  !$omp target teams distribute parallel do collapse(2) private(bE, bN, bW, bS, d)
  do j = 0, ny+1
    do i = 0, nx+1
      ! zera tudo; so a faixa de cada operador recebe valores
      dg(i,j,1:4) = 1.d0; ce(i,j,1:4) = 0.d0; cn(i,j,1:4) = 0.d0; idg(i,j,1:4) = 0.d0
      ! op 1: qx(i,j), i = 1..nx-1, j = 1..ny ; tangencial em y: fantasma = -q nas paredes j = 1/2 e ny+1/2
      if (i >= 1 .and. i <= nx-1 .and. j >= 1 .and. j <= ny) then
        d = idt + 0.5d0*(kdc(i,j) + kdc(i+1,j)) + 2.d0*cx + 2.d0*cy
        if (j == 1)  d = d + cy
        if (j == ny) d = d + cy
        dg(i,j,1) = d; idg(i,j,1) = 1.d0/d
        if (i < nx-1) ce(i,j,1) = cx
        if (j < ny)   cn(i,j,1) = cy
      end if
      ! op 2: qy(i,j), i = 1..nx, j = 1..ny-1 ; tangencial em x
      if (i >= 1 .and. i <= nx .and. j >= 1 .and. j <= ny-1) then
        d = idt + 0.5d0*(kdc(i,j) + kdc(i,j+1)) + 2.d0*cx + 2.d0*cy
        if (i == 1)  d = d + cx
        if (i == nx) d = d + cx
        dg(i,j,2) = d; idg(i,j,2) = 1.d0/d
        if (i < nx)   ce(i,j,2) = cx
        if (j < ny-1) cn(i,j,2) = cy
      end if
      ! ops 3 e 4: celulas, Neumann nas paredes (coeficiente de parede = 0)
      if (i >= 1 .and. i <= nx .and. j >= 1 .and. j <= ny) then
        bE = 0.d0; bW = 0.d0; bN = 0.d0; bS = 0.d0
        if (i < nx) bE = 1.d0/(idt + 0.5d0*(kdc(i,j) + kdc(i+1,j)))/ddx2
        if (i > 1)  bW = 1.d0/(idt + 0.5d0*(kdc(i,j) + kdc(i-1,j)))/ddx2
        if (j < ny) bN = 1.d0/(idt + 0.5d0*(kdc(i,j) + kdc(i,j+1)))/ddy2
        if (j > 1)  bS = 1.d0/(idt + 0.5d0*(kdc(i,j) + kdc(i,j-1)))/ddy2
        dg(i,j,3) = bE + bW + bN + bS; idg(i,j,3) = 1.d0/dg(i,j,3); ce(i,j,3) = bE; cn(i,j,3) = bN
        bE = 0.d0; bW = 0.d0; bN = 0.d0; bS = 0.d0
        if (i < nx) bE = 1.d0/ddx2
        if (i > 1)  bW = 1.d0/ddx2
        if (j < ny) bN = 1.d0/ddy2
        if (j > 1)  bS = 1.d0/ddy2
        dg(i,j,4) = bE + bW + bN + bS; idg(i,j,4) = 1.d0/dg(i,j,4); ce(i,j,4) = bE; cn(i,j,4) = bN
      end if
    end do
  end do
end subroutine monta_estencis

! zera o campo todo (com halo)
subroutine zera(a)
  double precision, intent(inout) :: a(0:,0:)
  integer :: i, j, nx, ny
  nx = e_nx; ny = e_ny
  !$omp target teams distribute parallel do collapse(2)
  do j = 0, ny+1
    do i = 0, nx+1
      a(i,j) = 0.d0
    end do
  end do
end subroutine zera

! subtrai a media nas celulas (operadores 3 e 4 sao singulares: constante e o nucleo)
subroutine tira_media(x)
  double precision, intent(inout) :: x(0:,0:)
  integer :: i, j, nx, ny
  double precision :: s
  nx = e_nx; ny = e_ny; s = 0.d0
  !$omp target teams distribute parallel do collapse(2) reduction(+:s) map(tofrom:s)
  do j = 1, ny
    do i = 1, nx
      s = s + x(i,j)
    end do
  end do
  s = s/(dble(nx)*dble(ny))
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 1, nx
      x(i,j) = x(i,j) - s
    end do
  end do
end subroutine tira_media

! CG precondicionado (Jacobi): resolve A xs = rhs para o operador op (xs entra como chute; fora da faixa = 0)
subroutine cg(op, nit)
  integer, intent(in) :: op
  integer, intent(out) :: nit
  integer :: i, j, i0, i1, j0, j1, k, o
  double precision :: rz, rz1, alfa, beta, s1, s2, pap, tol, bn
  call faixa(op, i0, i1, j0, j1); o = op
  call zera(dd)
  if (op >= 3) call tira_media(rhs)
  if (e_mg == 1) call mg_monta(op)
  ! r = b - A x ; z = r/dg ; |b|^2, |r|^2, r.z
  s1 = 0.d0; s2 = 0.d0; rz = 0.d0
  !$omp target teams distribute parallel do collapse(2) reduction(+:s1,s2,rz) map(tofrom:s1,s2,rz)
  do j = j0, j1
    do i = i0, i1
      rr(i,j) = rhs(i,j) - (dg(i,j,o)*xs(i,j) - ce(i,j,o)*xs(i+1,j) - ce(i-1,j,o)*xs(i-1,j) &
                                              - cn(i,j,o)*xs(i,j+1) - cn(i,j-1,o)*xs(i,j-1))
      zz(i,j) = rr(i,j)*idg(i,j,o)
      dd(i,j) = zz(i,j)
      s1 = s1 + rhs(i,j)*rhs(i,j); s2 = s2 + rr(i,j)*rr(i,j); rz = rz + rr(i,j)*zz(i,j)
    end do
  end do
  bn = sqrt(s1); tol = max(e_tol*bn, e_atol, 1.d-300)
  nit = 0
  if (sqrt(s2) <= tol .or. bn == 0.d0) return
  if (e_mg == 1) then   ! z = M r com um ciclo V; d = z
    call mg_aplica(op)
    rz = 0.d0
    !$omp target teams distribute parallel do collapse(2) reduction(+:rz) map(tofrom:rz)
    do j = j0, j1
      do i = i0, i1
        dd(i,j) = zz(i,j); rz = rz + rr(i,j)*zz(i,j)
      end do
    end do
  end if
  do k = 1, e_maxit
    ! Ad e d.Ad
    pap = 0.d0
    !$omp target teams distribute parallel do collapse(2) reduction(+:pap) map(tofrom:pap)
    do j = j0, j1
      do i = i0, i1
        ad(i,j) = dg(i,j,o)*dd(i,j) - ce(i,j,o)*dd(i+1,j) - ce(i-1,j,o)*dd(i-1,j) &
                                    - cn(i,j,o)*dd(i,j+1) - cn(i,j-1,o)*dd(i,j-1)
        pap = pap + dd(i,j)*ad(i,j)
      end do
    end do
    alfa = rz/pap
    ! x, r, z e as somas |r|^2, r.z
    s2 = 0.d0; rz1 = 0.d0
    !$omp target teams distribute parallel do collapse(2) reduction(+:s2,rz1) map(tofrom:s2,rz1)
    do j = j0, j1
      do i = i0, i1
        xs(i,j) = xs(i,j) + alfa*dd(i,j)
        rr(i,j) = rr(i,j) - alfa*ad(i,j)
        zz(i,j) = rr(i,j)*idg(i,j,o)
        s2 = s2 + rr(i,j)*rr(i,j); rz1 = rz1 + rr(i,j)*zz(i,j)
      end do
    end do
    nit = k
    if (sqrt(s2) <= tol) exit
    if (e_mg == 1) then
      call mg_aplica(op)
      rz1 = 0.d0
      !$omp target teams distribute parallel do collapse(2) reduction(+:rz1) map(tofrom:rz1)
      do j = j0, j1
        do i = i0, i1
          rz1 = rz1 + rr(i,j)*zz(i,j)
        end do
      end do
    end if
    beta = rz1/rz; rz = rz1
    !$omp target teams distribute parallel do collapse(2)
    do j = j0, j1
      do i = i0, i1
        dd(i,j) = zz(i,j) + beta*dd(i,j)
      end do
    end do
  end do
  if (op >= 3) call tira_media(xs)
end subroutine cg


!======================================================================================================
! Multigrid geometrico (precondicionador do CG), generico para os 4 operadores (estencil de 5 pontos).
!  - malha grossa por agregacao 2x2 (celula grossa I = filhas 2I-1, 2I; tamanhos impares permitidos);
!  - operador grosso montado do fino: acoplamentos que cruzam a face grossa, multiplicados por 1/2
!    (correcao conhecida da agregacao constante por partes para o laplaciano), e termos de reacao
!    (diagonal - soma dos acoplamentos: 1/dtf, arrasto, paredes) somados das filhas;
!  - suavizador Gauss-Seidel vermelho-preto; ciclo V simetrico (pre: V,P; pos: P,V); restricao = soma
!    das filhas (transposta da prolongacao constante) -> precondicionador simetrico, valido para o CG;
!  - nivel mais grosso: varias varreduras simetricas.
! Os niveis ficam em vetores 1D com deslocamento por nivel: k = off + i + (n1+2)*j, i = 0..n1+1, j = 0..n2+1.
!======================================================================================================
subroutine mg_dims(n1, n2)
  integer, intent(in) :: n1, n2
  integer :: l
  nlev = 1; ln1(1) = n1; ln2(1) = n2; loff(1) = 0
  do l = 2, MAXLEV
    if (ln1(l-1) <= 6 .or. ln2(l-1) <= 6) exit
    ln1(l) = (ln1(l-1) + 1)/2; ln2(l) = (ln2(l-1) + 1)/2
    loff(l) = loff(l-1) + (ln1(l-1) + 2)*(ln2(l-1) + 2)
    nlev = l
  end do
end subroutine mg_dims

integer function mg_total(n1, n2)
  integer, intent(in) :: n1, n2
  call mg_dims(n1, n2)
  mg_total = loff(nlev) + (ln1(nlev) + 2)*(ln2(nlev) + 2)
end function mg_total

! monta a hierarquia para o operador op (a partir de dg, ce, cn do nivel fino)
subroutine mg_monta(op)
  integer, intent(in) :: op
  integer :: i0, i1, j0, j1, l, i, j, o, n1, n2, sf, sc, of, oc, n1f, n2f, ii, jj, k, tot
  double precision :: re, a, b
  call faixa(op, i0, i1, j0, j1); o = op
  call mg_dims(i1, j1)
  tot = mgtot
  !$omp target teams distribute parallel do
  do k = 1, tot
    mdg(k) = 1.d0; mce(k) = 0.d0; mcn(k) = 0.d0; mx(k) = 0.d0; mb(k) = 0.d0; mr(k) = 0.d0
  end do
  n1 = ln1(1); n2 = ln2(1); sf = n1 + 2
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, n2
    do i = 1, n1
      mdg(i + sf*j) = dg(i,j,o); mce(i + sf*j) = ce(i,j,o); mcn(i + sf*j) = cn(i,j,o)
    end do
  end do
  do l = 2, nlev
    n1f = ln1(l-1); n2f = ln2(l-1); sf = n1f + 2; of = loff(l-1)
    n1 = ln1(l); n2 = ln2(l); sc = n1 + 2; oc = loff(l)
    ! acoplamentos grossos (metade da soma dos finos que cruzam a face grossa) e reacao (em mr, temporario)
    !$omp target teams distribute parallel do collapse(2) private(ii, jj, re, a, b)
    do j = 1, n2
      do i = 1, n1
        a = 0.d0; b = 0.d0; re = 0.d0
        do jj = 2*j-1, min(2*j, n2f)
          a = a + mce(of + min(2*i, n1f+1) + sf*jj)
        end do
        do ii = 2*i-1, min(2*i, n1f)
          b = b + mcn(of + ii + sf*min(2*j, n2f+1))
        end do
        do jj = 2*j-1, min(2*j, n2f)
          do ii = 2*i-1, min(2*i, n1f)
            re = re + mdg(of + ii + sf*jj) - mce(of + ii + sf*jj) - mce(of + ii-1 + sf*jj) &
                                           - mcn(of + ii + sf*jj) - mcn(of + ii + sf*(jj-1))
          end do
        end do
        if (2*i >= n1f) a = 0.d0
        if (2*j >= n2f) b = 0.d0
        mce(oc + i + sc*j) = 0.5d0*a; mcn(oc + i + sc*j) = 0.5d0*b; mr(oc + i + sc*j) = re
      end do
    end do
    !$omp target teams distribute parallel do collapse(2)
    do j = 1, n2
      do i = 1, n1
        mdg(oc + i + sc*j) = mr(oc + i + sc*j) + mce(oc + i + sc*j) + mce(oc + i-1 + sc*j) &
                                               + mcn(oc + i + sc*j) + mcn(oc + i + sc*(j-1))
        mr(oc + i + sc*j) = 0.d0
      end do
    end do
  end do
end subroutine mg_monta

! uma meia-varredura de Gauss-Seidel (cor = 0 ou 1) no nivel l
subroutine mg_gs(l, cor)
  integer, intent(in) :: l, cor
  integer :: i, j, n1, n2, s, o, k, c
  n1 = ln1(l); n2 = ln2(l); s = n1 + 2; o = loff(l); c = cor
  !$omp target teams distribute parallel do collapse(2) private(k)
  do j = 1, n2
    do i = 1, n1
      if (mod(i + j, 2) == c) then
        k = o + i + s*j
        mx(k) = (mb(k) + mce(k)*mx(k+1) + mce(k-1)*mx(k-1) + mcn(k)*mx(k+s) + mcn(k-s)*mx(k-s))/mdg(k)
      end if
    end do
  end do
end subroutine mg_gs

! residuo do nivel l restrito (soma das filhas) para mb do nivel l+1; zera mx do nivel l+1
subroutine mg_restringe(l)
  integer, intent(in) :: l
  integer :: i, j, n1, n2, s, o, k, n1c, n2c, sc, oc, ii, jj
  double precision :: r
  n1 = ln1(l); n2 = ln2(l); s = n1 + 2; o = loff(l)
  n1c = ln1(l+1); n2c = ln2(l+1); sc = n1c + 2; oc = loff(l+1)
  !$omp target teams distribute parallel do collapse(2) private(k)
  do j = 1, n2
    do i = 1, n1
      k = o + i + s*j
      mr(k) = mb(k) - (mdg(k)*mx(k) - mce(k)*mx(k+1) - mce(k-1)*mx(k-1) - mcn(k)*mx(k+s) - mcn(k-s)*mx(k-s))
    end do
  end do
  !$omp target teams distribute parallel do collapse(2) private(r, ii, jj)
  do j = 1, n2c
    do i = 1, n1c
      r = 0.d0
      do jj = 2*j-1, min(2*j, n2)
        do ii = 2*i-1, min(2*i, n1)
          r = r + mr(o + ii + s*jj)
        end do
      end do
      mb(oc + i + sc*j) = r; mx(oc + i + sc*j) = 0.d0
    end do
  end do
end subroutine mg_restringe

! prolongacao constante: x_l += x_{l+1}(pai)
subroutine mg_prolonga(l)
  integer, intent(in) :: l
  integer :: i, j, n1, n2, s, o, sc, oc
  n1 = ln1(l); n2 = ln2(l); s = n1 + 2; o = loff(l); sc = ln1(l+1) + 2; oc = loff(l+1)
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, n2
    do i = 1, n1
      mx(o + i + s*j) = mx(o + i + s*j) + mx(oc + (i+1)/2 + sc*((j+1)/2))
    end do
  end do
end subroutine mg_prolonga

! z = M r : um ciclo V a partir de x = 0 (rr -> zz, na faixa do operador op)
subroutine mg_aplica(op)
  integer, intent(in) :: op
  integer :: i, j, i0, i1, j0, j1, l, v, s
  call faixa(op, i0, i1, j0, j1); s = ln1(1) + 2
  !$omp target teams distribute parallel do collapse(2)
  do j = j0, j1
    do i = i0, i1
      mb(i + s*j) = rr(i,j); mx(i + s*j) = 0.d0
    end do
  end do
  do l = 1, nlev - 1
    do v = 1, e_nu1
      call mg_gs(l, 0); call mg_gs(l, 1)
    end do
    call mg_restringe(l)
  end do
  do v = 1, e_ncoarse
    call mg_gs(nlev, 0); call mg_gs(nlev, 1); call mg_gs(nlev, 1); call mg_gs(nlev, 0)
  end do
  do l = nlev - 1, 1, -1
    call mg_prolonga(l)
    do v = 1, e_nu1
      call mg_gs(l, 1); call mg_gs(l, 0)
    end do
  end do
  !$omp target teams distribute parallel do collapse(2)
  do j = j0, j1
    do i = i0, i1
      zz(i,j) = mx(i + s*j)
    end do
  end do
end subroutine mg_aplica

! Referencial movel: desce s linhas (a linha J recebe a J+s); topo: q = 0, pressoes copiam a ultima linha valida
subroutine esc_desloca(s)
  integer, intent(in) :: s
  call desloca_campo(qx, s, 0); call desloca_campo(qy, s, 0)
  call desloca_campo(pr, s, 1); call desloca_campo(pb, s, 1)
end subroutine esc_desloca

subroutine desloca_campo(a, s, modo)
  double precision, intent(inout) :: a(0:,0:)
  integer, intent(in) :: s, modo
  integer :: i, j, nx, ny, sl, md
  nx = e_nx; ny = e_ny; sl = s; md = modo
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 0, nx+1
      if (j + sl <= ny) then
        xs(i,j) = a(i,j+sl)
      else if (md == 1) then
        xs(i,j) = a(i,ny)
      else
        xs(i,j) = 0.d0
      end if
    end do
  end do
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 0, nx+1
      a(i,j) = xs(i,j)
    end do
  end do
end subroutine desloca_campo

! Um passo do escoamento (dtf). Antes: phis e drho atualizados (no dispositivo).
subroutine esc_passo()
  integer :: i, j, nx, ny, nit
  double precision :: idt, kfac, gx, gy, dx, dy, bf, fE, fW, fN, fS, utop
  nx = e_nx; ny = e_ny; dx = e_dx; dy = e_dy; idt = 1.d0/e_dtf
  kfac = e_nu*e_H/(e_W*e_W); gx = e_gx; gy = e_gy
  utop = 2.d0*e_utopo*e_nu/(dy*dy)   ! contribuicao da parede movel ao rhs de qx na linha j = ny

  ! amortecimento nas celulas e estencis
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 1, nx
      kdc(i,j) = kfac*phis(i,j)*phis(i,j)
    end do
  end do
  call monta_estencis()

  ! 0) pressao do empuxo: -lap pb = -div f  (f nas faces internas; nas paredes f.n nao entra)
  call zera(xs)
  !$omp target teams distribute parallel do collapse(2) private(fE, fW, fN, fS)
  do j = 1, ny
    do i = 1, nx
      fE = 0.d0; fW = 0.d0; fN = 0.d0; fS = 0.d0
      if (i < nx) fE = 0.5d0*((1.d0-phis(i,j))*drho(i,j) + (1.d0-phis(i+1,j))*drho(i+1,j))*gx
      if (i > 1)  fW = 0.5d0*((1.d0-phis(i,j))*drho(i,j) + (1.d0-phis(i-1,j))*drho(i-1,j))*gx
      if (j < ny) fN = 0.5d0*((1.d0-phis(i,j))*drho(i,j) + (1.d0-phis(i,j+1))*drho(i,j+1))*gy
      if (j > 1)  fS = 0.5d0*((1.d0-phis(i,j))*drho(i,j) + (1.d0-phis(i,j-1))*drho(i,j-1))*gy
      rhs(i,j) = -((fE - fW)/dx + (fN - fS)/dy)
      xs(i,j) = pb(i,j)
    end do
  end do
  call cg(4, nit); e_itcg(4) = nit
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 1, nx
      pb(i,j) = xs(i,j)
    end do
  end do

  ! 1a) qx*: rhs = qx/dtf + (f_x - dpb/dx) - dpr/dx ;  f nas faces = media de f_l*drho das duas celulas * g
  call zera(xs)
  !$omp target teams distribute parallel do collapse(2) private(bf)
  do j = 1, ny
    do i = 1, nx-1
      bf = 0.5d0*((1.d0-phis(i,j))*drho(i,j) + (1.d0-phis(i+1,j))*drho(i+1,j))
      rhs(i,j) = qx(i,j)*idt + bf*gx - (pb(i+1,j) - pb(i,j))/dx - (pr(i+1,j) - pr(i,j))/dx
      if (j == ny) rhs(i,j) = rhs(i,j) + utop
      xs(i,j) = qx(i,j)
    end do
  end do
  call cg(1, nit); e_itcg(1) = nit
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 1, nx-1
      qx(i,j) = xs(i,j)
    end do
  end do

  ! 1b) qy*
  call zera(xs)
  !$omp target teams distribute parallel do collapse(2) private(bf)
  do j = 1, ny-1
    do i = 1, nx
      bf = 0.5d0*((1.d0-phis(i,j))*drho(i,j) + (1.d0-phis(i,j+1))*drho(i,j+1))
      rhs(i,j) = qy(i,j)*idt + bf*gy - (pb(i,j+1) - pb(i,j))/dy - (pr(i,j+1) - pr(i,j))/dy
      xs(i,j) = qy(i,j)
    end do
  end do
  call cg(2, nit); e_itcg(2) = nit
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny-1
    do i = 1, nx
      qy(i,j) = xs(i,j)
    end do
  end do

  ! 2) Poisson: -div(b grad psi) = -div q*   (psi comeca de zero)
  call zera(xs)
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 1, nx
      rhs(i,j) = -((qx(i,j) - qx(i-1,j))/dx + (qy(i,j) - qy(i,j-1))/dy)
    end do
  end do
  call cg(3, nit); e_itcg(3) = nit

  ! 3) correcao: q = q* - b grad psi ; pr = pr + psi   (b*... = ce(.,.,3)*dx, cn(.,.,3)*dy)
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 1, nx-1
      qx(i,j) = qx(i,j) - ce(i,j,3)*dx*(xs(i+1,j) - xs(i,j))
    end do
  end do
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny-1
    do i = 1, nx
      qy(i,j) = qy(i,j) - cn(i,j,3)*dy*(xs(i,j+1) - xs(i,j))
    end do
  end do
  !$omp target teams distribute parallel do collapse(2)
  do j = 1, ny
    do i = 1, nx
      pr(i,j) = pr(i,j) + xs(i,j)
    end do
  end do
end subroutine esc_passo

end module escoamento
