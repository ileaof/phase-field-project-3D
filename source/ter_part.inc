! ter_part.inc -- copia c (cn = co) e particao KKS da celula: tmp_cl = cl, tmp_cs = k(cl) cl
cn(i,j,k) = co(i,j,k)
PP = phase_field_old(i,j,k)
if (h_quintico == 1) then
  hP = PP**3*(10.d0-15.d0*PP+6.d0*PP*PP)
else
  hP = PP*PP*(3.d0-2.d0*PP)
end if
tmp_cl(i,j,k) = cl_ter(co(i,j,k), hP, comp)
tmp_cs(i,j,k) = k_ter(tmp_cl(i,j,k), comp)*tmp_cl(i,j,k)
