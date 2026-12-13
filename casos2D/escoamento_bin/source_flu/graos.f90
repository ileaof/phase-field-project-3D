module graos
! source_flu: graos equiaxiais livres ("free-floating dendrites") no 2D binario com escoamento.
!
!  Nucleacao (Rappaz, gaussiana): cada celula de liquido tem, com probabilidade nuc_dens*dx*dy, um sitio com
!    super-resfriamento critico sorteado de uma gaussiana (media nuc_dTm, desvio nuc_sig). O sitio nucleia
!    quando T_L(c_l) - T >= limiar, com T_L(c) = Tm - Me*c. Semente: disco de raio nuc_r0 com o perfil tanh
!    da interface (largura esc_W); o soluto segue o KKS (c = c_l*(k h + 1 - h)) e o excesso rejeitado vai para
!    um anel de liquido em volta (soluto conservado). Orientacao: gaussiana em torno da direcao do fluxo de calor
!    (desvio nuc_sigt) ou, com nuc_sigt <= 0, uniforme em (-pi/4, pi/4).
!  Fragmentacao: pedacos da rede colunar que se soltam (pescoco refundido) viram corpos livres com a orientacao
!    da dendrita de origem (graos_fragmenta).
!    Os sitios andam com o liquido; as linhas novas do referencial movel recebem sitios novos.
!  Rotulo gid(i,j) (celulas com phi > thr): 0 = liquido, 1 = frente colunar inicial, >= 2 = graos nucleados.
!    A anisotropia da fase usa a orientacao do grao da celula (cqg, sqg).
!  Corpos rigidos (union-find): graos que se tocam (phi > 0,5 nas duas celulas) viram um corpo.
!    Estado do corpo: 1 = ligado a rede colunar (preso; e o que o referencial movel acompanha),
!    -1 = preso numa parede (lateral, ou o fundo), 0 = livre.
!  Movimento (dominio ficticio / DLM, Patankar): nas celulas de corpo livre o amortecimento e zero e o empuxo
!    e o da mistura (1-phi)*drho_l + phi*beta_s (beta_s = (rho_s - rho_l)/rho_0 > 0: o grao afunda). Depois do
!    passo do escoamento, a velocidade do corpo e a media de q ponderada por phi (phi > 0,5) e q e projetado para
!    essa velocidade rigida dentro do corpo. O grao (phi, c, rotulo, sitios) e transladado por celulas inteiras
!    quando o deslocamento acumulado passa de dx: em cada linha, o liquido da frente do trecho vai para tras
!    (troca), o que conserva o soluto exatamente. Sem rotacao nesta versao. A advecao do soluto e nula nas
!    faces que tocam celulas de corpo livre (o grao e transportado pela translacao).
use variaveis
use escoamento, only: qx, qy, e_dtf
implicit none
integer, parameter :: ngmax = 4000
double precision, parameter :: thr = 1.d-3, pi = 3.14159265358979d0
integer, allocatable :: gid(:,:), gid2(:,:), livre(:,:), fixg(:)
double precision, allocatable :: dtn(:,:), dtn2(:,:), cqg(:), sqg(:)
integer :: pai(0:ngmax), est(0:ngmax), raiz(0:ngmax)
double precision :: tetag(0:ngmax), desl(2,0:ngmax), Ub(2,0:ngmax)
integer :: ng = 1, nlivres = 0, nnucl = 0, nmov = 0
contains

  pure function h01(i, j, k, salt) result(ran)
    !$omp declare target
    integer, intent(in) :: i, j, k, salt
    double precision :: ran
    integer(kind=8) :: hval
    integer(kind=8), parameter :: C1 = int(z'ff51afd7ed558ccd',8)
    integer(kind=8), parameter :: C2 = int(z'c4ceb9fe1a85ec53',8)
    integer(kind=8), parameter :: MASK63 = int(z'7fffffffffffffff',8)
    hval = int(i,8)*2654435761_8 + int(j,8)*2246822519_8 + int(k,8)*3266489917_8 + int(salt,8)*374761393_8 + 7_8
    hval = ieor(hval, ishft(hval,-33)); hval = hval*C1
    hval = ieor(hval, ishft(hval,-33)); hval = hval*C2
    hval = ieor(hval, ishft(hval,-33))
    ran = real(iand(hval, MASK63), 8)/real(MASK63, 8)
  end function h01

  ! limiar de nucleacao do sitio da celula (i, linha global jg); 0 = sem sitio
  pure function sorteia(i, jg, p, dTm, sg, sem) result(v)
    !$omp declare target
    integer, intent(in) :: i, jg, sem
    double precision, intent(in) :: p, dTm, sg
    double precision :: v, u1, u2, z
    v = 0.d0
    if (h01(i, jg, 1, sem) < p) then
      u1 = max(h01(i, jg, 2, sem), 1.d-300); u2 = h01(i, jg, 3, sem)
      z = sqrt(-2.d0*log(u1))*cos(2.d0*3.14159265358979d0*u2)
      v = max(0.05d0, dTm + sg*z)
    end if
  end function sorteia

  pure function hq(P) result(h)
    double precision, intent(in) :: P
    double precision :: h
    h = P*P*P*(10.d0 - 15.d0*P + 6.d0*P*P)
  end function hq

  integer function acha(g)
    integer, intent(in) :: g
    integer :: r
    r = g
    do while (pai(r) /= r)
      r = pai(r)
    end do
    acha = r
  end function acha

  subroutine une(a, b)   ! a, b: raizes distintas
    integer, intent(in) :: a, b
    integer :: r, o, e
    r = min(a, b); o = max(a, b)
    if (est(a) == 1 .or. est(b) == 1) then
      e = 1
    else if (est(a) == -1 .or. est(b) == -1) then
      e = -1
    else
      e = 0
    end if
    pai(o) = r; est(r) = e
  end subroutine une

  subroutine graos_inicia()
    integer :: i, j, g
    double precision :: p
    allocate(gid(nx,ny), gid2(nx,ny), livre(nx,ny), dtn(nx,ny), dtn2(nx,ny))
    allocate(fixg(0:ngmax), cqg(0:ngmax), sqg(0:ngmax))
    gid = 0; gid2 = 0; livre = 0; dtn = 0.d0; dtn2 = 0.d0
    do g = 0, ngmax
      pai(g) = g; est(g) = 0; raiz(g) = g
    end do
    est(1) = 1
    tetag = TETA_0(1,1,1); desl = 0.d0; Ub = 0.d0
    cqg = cos(ANI*TETA_0(1,1,1)); sqg = sin(ANI*TETA_0(1,1,1))
    fixg = 0; fixg(1) = 1
    call teste_disco()
    p = nuc_dens*dx*dy
    do j = 1, ny
      do i = 1, nx
        if (phase_field_old(i,j) > thr) gid(i,j) = 1
        if (nuc_liga == 1 .and. phase_field_old(i,j) <= thr) dtn(i,j) = sorteia(i, j, p, nuc_dTm, nuc_sig, nuc_sem)
      end do
    end do
    gid2 = gid
    !$omp target enter data map(to: gid, gid2, livre, dtn, dtn2, fixg, cqg, sqg)
    if (nuc_liga == 1) write(*,'(A,I0,A,ES10.3,A,F6.2,A,F6.2,A)') 'graos: ', count(dtn > 0.d0), &
        ' sitios de nucleacao (', p, ' por celula; dT_N = ', nuc_dTm, ' +- ', nuc_sig, ' K)'
  end subroutine graos_inicia

  ! SO PARA TESTE: com a variavel de ambiente FLU_TESTE_FRAG = raio em um, poe um disco solido solto no centro do
  ! dominio (perfil tanh, c = k c0 dentro), que nasce rotulado como frente colunar (gid = 1); a fragmentacao
  ! tem de reconhece-lo como pedaco solto e o grao tem de afundar.
  subroutine teste_disco()
    character(len=32) :: v
    integer :: i, j, st
    double precision :: Rd, rr, P, h
    call get_environment_variable("FLU_TESTE_FRAG", v, status=st)
    if (st /= 0) return
    read(v,*) Rd; Rd = Rd*1.d-6
    do j = 1, ny
      do i = 1, nx
        rr = sqrt(((i - nx/2)*dx)**2 + ((j - ny/2)*dy)**2)
        P = 0.5d0*(1.d0 - tanh(2.d0*(rr - Rd)/esc_W))
        if (P > phase_field_old(i,j)) then
          phase_field_old(i,j) = P; h = hq(P)
          conc_soluto_old(i,j) = C0*(Ke*h + 1.d0 - h)
        end if
      end do
    end do
    phase_field_new = phase_field_old; conc_soluto_new = conc_soluto_old
    !$omp target update to(phase_field_old, phase_field_new, conc_soluto_old, conc_soluto_new)
    write(*,'(A,F6.2,A)') 'TESTE: disco solto de raio ', Rd*1d6, ' um no centro (rotulado como frente colunar)'
  end subroutine teste_disco

  subroutine copia_dispositivo()   ! old -> new de phi e c (no dispositivo)
    integer :: i, j, nnx, nny
    nnx = nx; nny = ny
    !$omp target teams distribute parallel do collapse(2)
    do j = 1, nny
      do i = 1, nnx
        phase_field_new(i,j) = phase_field_old(i,j)
        conc_soluto_new(i,j) = conc_soluto_old(i,j)
      end do
    end do
  end subroutine copia_dispositivo

  subroutine marca_livre()   ! livre(i,j) = 1 nas celulas de corpo livre (no dispositivo)
    integer :: i, j, nnx, nny, g
    nnx = nx; nny = ny
    !$omp target teams distribute parallel do collapse(2) private(g)
    do j = 1, nny
      do i = 1, nnx
        g = gid(i,j)
        livre(i,j) = 0
        if (g > 0) then
          if (fixg(g) == 0) livre(i,j) = 1
        end if
      end do
    end do
  end subroutine marca_livre

  ! rotulo das celulas novas (phi > thr) pelo vizinho de maior phi; celulas que refundiram voltam a 0
  subroutine graos_rotula()
    integer :: i, j, g, nnx, nny, ii, jj, k
    double precision :: p, pm, pv
    nnx = nx; nny = ny
    !$omp target teams distribute parallel do collapse(2) private(g, p, pm, pv, ii, jj, k)
    do j = 1, nny
      do i = 1, nnx
        g = gid(i,j); p = phase_field_new(i,j)
        if (g == 0 .and. p > thr) then
          pm = -1.d0
          do k = 1, 4
            ii = i; jj = j
            if (k == 1) ii = min(i+1, nnx)
            if (k == 2) ii = max(i-1, 1)
            if (k == 3) jj = min(j+1, nny)
            if (k == 4) jj = max(j-1, 1)
            pv = phase_field_new(ii,jj)
            if (gid(ii,jj) > 0 .and. pv > pm) then
              g = gid(ii,jj); pm = pv
            end if
          end do
        else if (g > 0 .and. p < 0.1d0*thr) then
          g = 0
        end if
        gid2(i,j) = g
      end do
    end do
    !$omp target teams distribute parallel do collapse(2) private(g)
    do j = 1, nny
      do i = 1, nnx
        g = gid2(i,j)
        gid(i,j) = g
        livre(i,j) = 0
        if (g > 0) then
          if (fixg(g) == 0) livre(i,j) = 1
        end if
      end do
    end do
  end subroutine graos_rotula

  subroutine atualiza_estados()
    integer :: g
    nlivres = 0
    do g = 0, ng
      raiz(g) = acha(g)
      fixg(g) = est(raiz(g))
    end do
    fixg(0) = 0
    do g = 2, ng
      if (raiz(g) == g .and. est(g) == 0) nlivres = nlivres + 1
    end do
    !$omp target update to(fixg)
    call marca_livre()
  end subroutine atualiza_estados

  ! nucleacao: conta os sitios ativados na GPU; se houver, poe as sementes no host
  subroutine graos_nucleia()
    integer :: i, j, nc, nnx, nny, k, n, m, nr, nrr, ns, ii, jj
    double precision :: T0l, gTl, vTl, yofl, dyl, tl, TPl, Tml, Mel, T, dTl, W, R0, rad, r, P, h, cl, cn, dc, dex, dtn0
    integer, allocatable :: ci(:), cj(:)
    double precision, allocatable :: ce(:)
    logical :: ok, mudou
    nnx = nx; nny = ny; T0l = T0; gTl = gradT; vTl = velT; yofl = yoff; dyl = dy; tl = it*DELTA_T; TPl = TP
    Tml = Tm; Mel = Me
    nc = 0
    !$omp target teams distribute parallel do collapse(2) reduction(+:nc) map(tofrom:nc) private(T, dTl)
    do j = 2, nny-1
      do i = 2, nnx-1
        if (dtn(i,j) > 0.d0 .and. gid(i,j) == 0 .and. phase_field_old(i,j) < thr) then
          if (gTl > 0.d0) then
            T = T0l + gTl*((j-1)*dyl + yofl - vTl*tl)
          else
            T = TPl
          end if
          dTl = Tml - Mel*conc_soluto_old(i,j) - T
          if (dTl >= dtn(i,j)) nc = nc + 1
        end if
      end do
    end do
    if (nc == 0) return
    !$omp target update from(phase_field_old, conc_soluto_old, gid, dtn)
    allocate(ci(nc), cj(nc), ce(nc)); n = 0
    do j = 2, ny-1
      do i = 2, nx-1
        if (dtn(i,j) > 0.d0 .and. gid(i,j) == 0 .and. phase_field_old(i,j) < thr) then
          if (gradT > 0.d0) then
            T = T0 + gradT*((j-1)*dy + yoff - velT*tl)
          else
            T = TP
          end if
          dTl = Tm - Me*conc_soluto_old(i,j) - T
          if (dTl >= dtn(i,j) .and. n < nc) then
            n = n + 1; ci(n) = i; cj(n) = j; ce(n) = dTl - dtn(i,j)
          end if
        end if
      end do
    end do
    W = esc_W; R0 = nuc_r0; rad = R0 + 3.d0*W
    nr = ceiling((R0 + 6.d0*W)/dx); nrr = ceiling(rad/dx)
    mudou = .false.
    do m = 1, min(n, 50)
      k = maxloc(ce(1:n), 1)
      i = ci(k); j = cj(k); dex = ce(k); ce(k) = -1.d300
      if (dtn(i,j) <= 0.d0) cycle            ! ja consumido por uma semente vizinha
      dtn0 = dtn(i,j); dtn(i,j) = 0.d0
      if (ng >= ngmax) cycle
      if (i-nr < 4 .or. i+nr > nx-3 .or. j-nr < 4 .or. j+nr > ny-3) cycle
      ok = .true.
      do jj = j-nr, j+nr
        do ii = i-nr, i+nr
          if (gid(ii,jj) /= 0 .or. phase_field_old(ii,jj) > thr) ok = .false.
        end do
      end do
      if (.not. ok) cycle
      ng = ng + 1
      if (nuc_sigt > 0.d0) then
        ! gaussiana em torno da direcao do fluxo de calor (Teta_0), trazida para (-45, 45] graus (simetria 4)
        tetag(ng) = TETA_0(1,1,1) + nuc_sigt*pi/180.d0*sqrt(-2.d0*log(max(h01(ng, 0, 9, nuc_sem), 1.d-300))) &
                    *cos(2.d0*pi*h01(ng, 0, 10, nuc_sem))
        tetag(ng) = tetag(ng) - (pi/2.d0)*nint(tetag(ng)/(pi/2.d0))
      else
        tetag(ng) = (2.d0*h01(ng, 0, 9, nuc_sem) - 1.d0)*pi/4.d0
      end if
      cqg(ng) = cos(ANI*tetag(ng)); sqg(ng) = sin(ANI*tetag(ng))
      pai(ng) = ng; est(ng) = 0; desl(:,ng) = 0.d0; Ub(:,ng) = 0.d0
      dc = 0.d0
      do jj = j-nrr, j+nrr
        do ii = i-nrr, i+nrr
          r = sqrt(((ii-i)*dx)**2 + ((jj-j)*dy)**2)
          if (r > rad) cycle
          dtn(ii,jj) = 0.d0
          P = 0.5d0*(1.d0 - tanh(2.d0*(r - R0)/W))
          if (P <= phase_field_old(ii,jj)) cycle
          h = hq(phase_field_old(ii,jj)); cl = conc_soluto_old(ii,jj)/(Ke*h + 1.d0 - h)
          h = hq(P); cn = cl*(Ke*h + 1.d0 - h)
          dc = dc + conc_soluto_old(ii,jj) - cn
          conc_soluto_old(ii,jj) = cn; phase_field_old(ii,jj) = P
          if (P > thr) gid(ii,jj) = ng
        end do
      end do
      ns = 0
      do jj = j-nr, j+nr
        do ii = i-nr, i+nr
          r = sqrt(((ii-i)*dx)**2 + ((jj-j)*dy)**2)
          if (r > rad .and. r <= R0 + 6.d0*W) ns = ns + 1
        end do
      end do
      do jj = j-nr, j+nr
        do ii = i-nr, i+nr
          r = sqrt(((ii-i)*dx)**2 + ((jj-j)*dy)**2)
          if (r > rad .and. r <= R0 + 6.d0*W) conc_soluto_old(ii,jj) = conc_soluto_old(ii,jj) + dc/ns
        end do
      end do
      nnucl = nnucl + 1; mudou = .true.
      write(*,'(A,I5,A,F8.2,A,F8.2,A,F7.1,A,F6.2,A,ES10.3,A)') 'nucleacao: grao ', ng, ' em x = ', (i-1)*dx*1d6, &
          ' um, y = ', ((j-1)*dy + yoff)*1d6, ' um (real); theta = ', tetag(ng)*180.d0/pi, ' graus; dT = ', &
          dtn0 + dex, ' K; t = ', tl, ' s'
    end do
    deallocate(ci, cj, ce)
    !$omp target update to(dtn)
    if (mudou) then
      !$omp target update to(phase_field_old, conc_soluto_old, gid, cqg, sqg)
      call copia_dispositivo()
      call atualiza_estados()
    end if
  end subroutine graos_nucleia

  ! contatos e estados dos corpos (no host); so se houver corpo livre
  subroutine graos_corpos()
    integer :: i, j, a, b, nl0
    if (nlivres == 0) return
    nl0 = nlivres
    !$omp target update from(phase_field_old, gid)
    do j = 3, ny-2
      do i = 3, nx-2
        if (phase_field_old(i,j) <= 0.5d0 .or. gid(i,j) == 0) cycle
        a = acha(gid(i,j))
        if (phase_field_old(i+1,j) > 0.5d0 .and. gid(i+1,j) > 0) then
          b = acha(gid(i+1,j))
          if (a /= b) then
            call une(a, b); a = acha(gid(i,j))
          end if
        end if
        if (phase_field_old(i,j+1) > 0.5d0 .and. gid(i,j+1) > 0) then
          b = acha(gid(i,j+1))
          if (a /= b) then
            call une(a, b); a = acha(gid(i,j))
          end if
        end if
        if (est(a) == 0 .and. (i <= 4 .or. i >= nx-3 .or. j <= 4)) est(a) = -1
      end do
    end do
    call atualiza_estados()
    if (nlivres /= nl0) write(*,'(A,I8,A,I4,A,I4)') 'graos: it ', it, '  corpos livres ', nl0, ' -> ', nlivres
  end subroutine graos_corpos

  ! depois do passo do escoamento: velocidade dos corpos livres, projecao rigida de q e translacao
  subroutine graos_move()
    integer :: i, j, ii, jj, r, ra, g, s, nfx, nfy
    double precision :: sw(0:ngmax), su(0:ngmax), sv(0:ngmax), uc, vc, w, P
    logical :: precisa
    if (nlivres == 0) return
    nfx = nx - 2; nfy = ny - 2
    !$omp target update from(qx, qy)
    sw = 0.d0; su = 0.d0; sv = 0.d0
    do j = 2, ny-1
      do i = 2, nx-1
        g = gid(i,j)
        if (g == 0) cycle
        r = raiz(g)
        if (est(r) /= 0) cycle
        P = phase_field_old(i,j)
        if (P <= 0.5d0) cycle
        ii = i - 1; jj = j - 1
        uc = 0.5d0*(qx(ii,jj) + qx(ii-1,jj)); vc = 0.5d0*(qy(ii,jj) + qy(ii,jj-1))
        sw(r) = sw(r) + P; su(r) = su(r) + P*uc; sv(r) = sv(r) + P*vc
      end do
    end do
    do r = 2, ng
      if (raiz(r) == r .and. est(r) == 0 .and. sw(r) > 0.d0) then
        Ub(1,r) = su(r)/sw(r); Ub(2,r) = sv(r)/sw(r)
      else
        Ub(:,r) = 0.d0
      end if
    end do
    ! projecao rigida: faces com as duas celulas no mesmo corpo livre
    do jj = 1, nfy
      do ii = 1, nfx - 1
        g = gid(ii+1,jj+1)
        if (g == 0 .or. gid(ii+2,jj+1) == 0) cycle
        ra = raiz(g)
        if (est(ra) /= 0 .or. raiz(gid(ii+2,jj+1)) /= ra) cycle
        w = min(1.d0, 0.5d0*(phase_field_old(ii+1,jj+1) + phase_field_old(ii+2,jj+1)))
        qx(ii,jj) = qx(ii,jj) + w*(Ub(1,ra) - qx(ii,jj))
      end do
    end do
    do jj = 1, nfy - 1
      do ii = 1, nfx
        g = gid(ii+1,jj+1)
        if (g == 0 .or. gid(ii+1,jj+2) == 0) cycle
        ra = raiz(g)
        if (est(ra) /= 0 .or. raiz(gid(ii+1,jj+2)) /= ra) cycle
        w = min(1.d0, 0.5d0*(phase_field_old(ii+1,jj+1) + phase_field_old(ii+1,jj+2)))
        qy(ii,jj) = qy(ii,jj) + w*(Ub(2,ra) - qy(ii,jj))
      end do
    end do
    !$omp target update to(qx, qy)
    ! deslocamento acumulado e translacao por celulas
    precisa = .false.
    do r = 2, ng
      if (raiz(r) == r .and. est(r) == 0) then
        desl(:,r) = desl(:,r) + Ub(:,r)*e_dtf
        if (abs(desl(1,r)) >= dx .or. abs(desl(2,r)) >= dy) precisa = .true.
      end if
    end do
    if (.not. precisa) return
    !$omp target update from(conc_soluto_old, dtn)
    do r = 2, ng
      if (raiz(r) /= r .or. est(r) /= 0) cycle
      do while (abs(desl(1,r)) >= dx)
        s = int(sign(1.d0, desl(1,r)))
        if (.not. translada(r, 1, s)) then
          desl(1,r) = 0.d0; exit
        end if
        desl(1,r) = desl(1,r) - s*dx; nmov = nmov + 1
      end do
      do while (abs(desl(2,r)) >= dy)
        s = int(sign(1.d0, desl(2,r)))
        if (.not. translada(r, 2, s)) then
          desl(2,r) = 0.d0; exit
        end if
        desl(2,r) = desl(2,r) - s*dy; nmov = nmov + 1
      end do
    end do
    !$omp target update to(phase_field_old, conc_soluto_old, gid, dtn)
    call copia_dispositivo()
    call marca_livre()
  end subroutine graos_move

  ! translada o corpo r de uma celula na direcao d (1 = x, 2 = y), sentido s; .false. se bloqueado
  logical function translada(r, d, s)
    integer, intent(in) :: r, d, s
    integer :: L, nL, nP, p, a, e, t, pass
    if (d == 1) then
      nL = ny; nP = nx
    else
      nL = nx; nP = ny
    end if
    translada = .true.
    do pass = 1, 2
      do L = 2, nL-1
        p = 2
        do while (p <= nP-1)
          if (.not. membro(p)) then
            p = p + 1; cycle
          end if
          a = p
          do while (p + 1 <= nP-1)
            if (.not. membro(p+1)) exit
            p = p + 1
          end do
          e = p
          if (s > 0) then
            t = e + 1
          else
            t = a - 1
          end if
          if (pass == 1) then
            if (t < 4 .or. t > nP-3) then
              translada = .false.; return
            end if
            if (gid(ix(t), jx(t)) /= 0) then
              translada = .false.; return
            end if
            p = e + 1
          else
            call move_trecho(a, e, t)
            if (s > 0) then
              p = e + 2
            else
              p = e + 1
            end if
          end if
        end do
      end do
    end do
  contains
    integer function ix(pp)
      integer, intent(in) :: pp
      if (d == 1) then
        ix = pp
      else
        ix = L
      end if
    end function ix
    integer function jx(pp)
      integer, intent(in) :: pp
      if (d == 1) then
        jx = L
      else
        jx = pp
      end if
    end function jx
    logical function membro(pp)
      integer, intent(in) :: pp
      integer :: gg
      gg = gid(ix(pp), jx(pp))
      membro = .false.
      if (gg > 0) membro = (raiz(gg) == r)
    end function membro
    subroutine move_trecho(a0, e0, t0)
      integer, intent(in) :: a0, e0, t0
      integer :: k, gt
      double precision :: pt, ct, dt0
      pt = phase_field_old(ix(t0), jx(t0)); ct = conc_soluto_old(ix(t0), jx(t0))
      gt = gid(ix(t0), jx(t0)); dt0 = dtn(ix(t0), jx(t0))
      if (s > 0) then
        do k = e0, a0, -1
          call copia_cel(k, k+1)
        end do
        call poe_cel(a0, pt, ct, gt, dt0)
      else
        do k = a0, e0
          call copia_cel(k, k-1)
        end do
        call poe_cel(e0, pt, ct, gt, dt0)
      end if
    end subroutine move_trecho
    subroutine copia_cel(de, para)
      integer, intent(in) :: de, para
      phase_field_old(ix(para), jx(para)) = phase_field_old(ix(de), jx(de))
      conc_soluto_old(ix(para), jx(para)) = conc_soluto_old(ix(de), jx(de))
      gid(ix(para), jx(para)) = gid(ix(de), jx(de))
      dtn(ix(para), jx(para)) = dtn(ix(de), jx(de))
    end subroutine copia_cel
    subroutine poe_cel(pp, pv, cv, gv, dv)
      integer, intent(in) :: pp, gv
      double precision, intent(in) :: pv, cv, dv
      phase_field_old(ix(pp), jx(pp)) = pv; conc_soluto_old(ix(pp), jx(pp)) = cv
      gid(ix(pp), jx(pp)) = gv; dtn(ix(pp), jx(pp)) = dv
    end subroutine poe_cel
  end function translada

  ! referencial movel: desce s linhas (chamado depois de deslocar phi e c); jd = jdesl antes do deslocamento
  subroutine graos_desloca(s, jd)
    integer, intent(in) :: s, jd
    integer :: i, j, nnx, nny, sl, jdl, liga, sem
    double precision :: p, dTm, sg
    nnx = nx; nny = ny; sl = s; jdl = jd; liga = nuc_liga; sem = nuc_sem
    p = nuc_dens*dx*dy; dTm = nuc_dTm; sg = nuc_sig
    !$omp target teams distribute parallel do collapse(2)
    do j = 1, nny
      do i = 1, nnx
        if (j <= nny - sl) then
          gid2(i,j) = gid(i,j+sl); dtn2(i,j) = dtn(i,j+sl)
        else
          gid2(i,j) = 0; dtn2(i,j) = 0.d0
          if (liga == 1) dtn2(i,j) = sorteia(i, j + jdl + sl, p, dTm, sg, sem)
        end if
      end do
    end do
    !$omp target teams distribute parallel do collapse(2)
    do j = 1, nny
      do i = 1, nnx
        gid(i,j) = gid2(i,j); dtn(i,j) = dtn2(i,j)
      end do
    end do
    call marca_livre()
  end subroutine graos_desloca

  ! Fragmentacao: componentes conexas (4-vizinhos, phi > 0,5) de corpos presos que nao tocam o fundo (j <= 4) nem
  ! as paredes laterais viraram pedacos soltos (p.ex. braco secundario cujo pescoco refundiu pelo liquido rico
  ! em soluto trazido pela conveccao). Cada pedaco vira um corpo livre novo; os graos novos herdam a orientacao
  ! do grao de origem. As celulas da interface difusa (thr < phi <= 0,5) sao redistribuidas pelo nucleo
  ! (phi > 0,5) mais proximo (busca em largura com varias fontes). Pedacos com menos de nfmin celulas sao ignorados.
  subroutine graos_fragmenta()
    integer, parameter :: nfmin = 30
    integer, allocatable :: comp(:,:), fila(:), lab(:,:)
    logical, allocatable :: ancora(:)
    integer, allocatable :: tam(:)
    integer :: i, j, k, nc, ini, fim, ii, jj, q, g, gn, c, nfrag, primeiro, mapa_n
    integer :: mapa_old(200), mapa_new(200)
    integer, parameter :: di(4) = (/1, -1, 0, 0/), dj(4) = (/0, 0, 1, -1/)
    !$omp target update from(phase_field_old, gid)
    allocate(comp(nx,ny), fila(nx*ny), lab(nx,ny))
    comp = 0; nc = 0
    allocate(ancora(nx*ny/2 + 1), tam(nx*ny/2 + 1))
    do j = 2, ny-1
      do i = 2, nx-1
        if (comp(i,j) /= 0 .or. phase_field_old(i,j) <= 0.5d0 .or. gid(i,j) == 0) cycle
        if (est(raiz(gid(i,j))) == 0) cycle
        nc = nc + 1; ancora(nc) = .false.; tam(nc) = 0
        ini = 1; fim = 1; fila(1) = i + (j-1)*nx; comp(i,j) = nc
        do while (ini <= fim)
          q = fila(ini); ini = ini + 1
          ii = mod(q-1, nx) + 1; jj = (q-1)/nx + 1
          tam(nc) = tam(nc) + 1
          if (jj <= 4 .or. ii <= 4 .or. ii >= nx-3) ancora(nc) = .true.
          do k = 1, 4
            if (ii+di(k) < 2 .or. ii+di(k) > nx-1 .or. jj+dj(k) < 2 .or. jj+dj(k) > ny-1) cycle
            if (comp(ii+di(k),jj+dj(k)) /= 0) cycle
            if (phase_field_old(ii+di(k),jj+dj(k)) <= 0.5d0 .or. gid(ii+di(k),jj+dj(k)) == 0) cycle
            if (est(raiz(gid(ii+di(k),jj+dj(k)))) == 0) cycle
            fim = fim + 1; fila(fim) = ii+di(k) + (jj+dj(k)-1)*nx; comp(ii+di(k),jj+dj(k)) = nc
          end do
        end do
      end do
    end do
    nfrag = 0
    do c = 1, nc
      if (.not. ancora(c) .and. tam(c) >= nfmin) nfrag = nfrag + 1
    end do
    if (nfrag == 0) then
      deallocate(comp, fila, lab, ancora, tam); return
    end if
    ! novos graos para cada (pedaco, grao de origem); os do mesmo pedaco formam um corpo livre
    lab = -2                                     ! -2: fora (liquido); -1: interface difusa a redistribuir
    do c = 1, nc
      if (ancora(c) .or. tam(c) < nfmin) cycle
      mapa_n = 0; primeiro = 0
      do j = 2, ny-1
        do i = 2, nx-1
          if (comp(i,j) /= c) cycle
          g = gid(i,j); gn = 0
          do k = 1, mapa_n
            if (mapa_old(k) == g) gn = mapa_new(k)
          end do
          if (gn == 0) then
            if (ng >= ngmax .or. mapa_n >= 200) cycle
            ng = ng + 1; gn = ng; mapa_n = mapa_n + 1; mapa_old(mapa_n) = g; mapa_new(mapa_n) = gn
            tetag(gn) = tetag(g); cqg(gn) = cqg(g); sqg(gn) = sqg(g)
            pai(gn) = gn; est(gn) = 0; desl(:,gn) = 0.d0; Ub(:,gn) = 0.d0
            if (primeiro == 0) then
              primeiro = gn
            else
              pai(gn) = primeiro
            end if
          end if
          gid(i,j) = gn
        end do
      end do
      write(*,'(A,I8,A,I6,A,I4,A,F8.2,A)') 'fragmentacao: it ', it, '  pedaco com ', tam(c), ' celulas -> grao ', &
          primeiro, ' (', tam(c)*dx*dy*1d12, ' um2)'
    end do
    ! interface difusa: redistribui pelo nucleo mais proximo
    fim = 0
    do j = 1, ny
      do i = 1, nx
        if (gid(i,j) > 0 .and. phase_field_old(i,j) > 0.5d0) then
          lab(i,j) = gid(i,j); fim = fim + 1; fila(fim) = i + (j-1)*nx
        else if (gid(i,j) > 0) then
          lab(i,j) = -1
        end if
      end do
    end do
    ini = 1
    do while (ini <= fim)
      q = fila(ini); ini = ini + 1
      ii = mod(q-1, nx) + 1; jj = (q-1)/nx + 1
      do k = 1, 4
        if (ii+di(k) < 1 .or. ii+di(k) > nx .or. jj+dj(k) < 1 .or. jj+dj(k) > ny) cycle
        if (lab(ii+di(k),jj+dj(k)) /= -1) cycle
        lab(ii+di(k),jj+dj(k)) = lab(ii,jj); fim = fim + 1; fila(fim) = ii+di(k) + (jj+dj(k)-1)*nx
      end do
    end do
    do j = 1, ny
      do i = 1, nx
        if (lab(i,j) > 0) gid(i,j) = lab(i,j)
      end do
    end do
    deallocate(comp, fila, lab, ancora, tam)
    !$omp target update to(gid, cqg, sqg)
    call atualiza_estados()
  end subroutine graos_fragmenta

  subroutine graos_resumo()
    integer :: r
    double precision :: um
    um = 0.d0
    do r = 2, ng
      if (raiz(r) == r .and. est(r) == 0) um = max(um, hypot(Ub(1,r), Ub(2,r)))
    end do
    write(*,'(A,I5,A,I5,A,I5,A,ES10.3,A,I7)') '   graos: nucleados ', nnucl, '  corpos livres ', nlivres, &
        '  graos ', ng-1, '  max|U_grao| = ', um, ' m/s  translacoes ', nmov
  end subroutine graos_resumo

end module graos
