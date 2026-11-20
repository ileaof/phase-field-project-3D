! ============================================================================
! ter_body.inc -- difusao de um soluto da liga ternaria, por celula (CPU e GPU)
! ----------------------------------------------------------------------------
! dc/dt = div[ Dl (1-h) grad cl + Ds h grad cs ], cl e cs da particao KKS com
! k = k(cl), calculados antes por celula (ter_part.inc) em tmp_cl e tmp_cs. Fluxos nas faces com h medio aritmetico; fluxo zero nas
! paredes pela decoracao do contorno. Conserva o soluto por construcao.
! ============================================================================
PP = phase_field_old(i,j,k)
PE = phase_field_old(i+1,j,k) ; PW = phase_field_old(i-1,j,k)
PN = phase_field_old(i,j+1,k) ; PS = phase_field_old(i,j-1,k)
PT = phase_field_old(i,j,k+1) ; PB = phase_field_old(i,j,k-1)

if (h_quintico == 1) then
  hP = PP**3*(10.d0-15.d0*PP+6.d0*PP*PP)
  hE = PE**3*(10.d0-15.d0*PE+6.d0*PE*PE)
  hW = PW**3*(10.d0-15.d0*PW+6.d0*PW*PW)
  hN = PN**3*(10.d0-15.d0*PN+6.d0*PN*PN)
  hS = PS**3*(10.d0-15.d0*PS+6.d0*PS*PS)
  hT = PT**3*(10.d0-15.d0*PT+6.d0*PT*PT)
  hB = PB**3*(10.d0-15.d0*PB+6.d0*PB*PB)
else
  hP = PP*PP*(3.d0-2.d0*PP)
  hE = PE*PE*(3.d0-2.d0*PE)
  hW = PW*PW*(3.d0-2.d0*PW)
  hN = PN*PN*(3.d0-2.d0*PN)
  hS = PS*PS*(3.d0-2.d0*PS)
  hT = PT*PT*(3.d0-2.d0*PT)
  hB = PB*PB*(3.d0-2.d0*PB)
end if

lP = tmp_cl(i,j,k)   ; sP = tmp_cs(i,j,k)
lE = tmp_cl(i+1,j,k) ; sE = tmp_cs(i+1,j,k)
lW = tmp_cl(i-1,j,k) ; sW = tmp_cs(i-1,j,k)
lN = tmp_cl(i,j+1,k) ; sN = tmp_cs(i,j+1,k)
lS = tmp_cl(i,j-1,k) ; sS = tmp_cs(i,j-1,k)
lT = tmp_cl(i,j,k+1) ; sT = tmp_cs(i,j,k+1)
lB = tmp_cl(i,j,k-1) ; sB = tmp_cs(i,j,k-1)

hf = 0.5d0*(hP+hE) ; fe = Dl*(1.d0-hf)*(lE-lP) + Ds*hf*(sE-sP)
hf = 0.5d0*(hP+hW) ; fw = Dl*(1.d0-hf)*(lP-lW) + Ds*hf*(sP-sW)
hf = 0.5d0*(hP+hN) ; fn = Dl*(1.d0-hf)*(lN-lP) + Ds*hf*(sN-sP)
hf = 0.5d0*(hP+hS) ; fs = Dl*(1.d0-hf)*(lP-lS) + Ds*hf*(sP-sS)
hf = 0.5d0*(hP+hT) ; ft = Dl*(1.d0-hf)*(lT-lP) + Ds*hf*(sT-sP)
hf = 0.5d0*(hP+hB) ; fb = Dl*(1.d0-hf)*(lP-lB) + Ds*hf*(sP-sB)

! Fluxo exatamente zero nas faces das paredes. A celula fantasma tem a mesma c da
! vizinha, mas phi nao (a fase copia duas camadas), logo cl difere e vazaria soluto.
if (i == 2)    fw = 0.d0
if (i == nx-1) fe = 0.d0
if (j == 2)    fs = 0.d0
if (j == ny-1) fn = 0.d0
if (k == 2)    fb = 0.d0
if (k == nz-1) ft = 0.d0

cn(i,j,k) = co(i,j,k) + DELTA_T*( InvDX*(fe-fw) + InvDY*(fn-fs) + InvDZ*(ft-fb) )
