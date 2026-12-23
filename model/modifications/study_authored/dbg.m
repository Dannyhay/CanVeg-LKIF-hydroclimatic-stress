cv_cfg.year=2012; cv_cfg.variant='dbg'; cv_cfg.arm='N'; cv_cfg.tag='DBG'; cv_cfg.vcopt=60; cv_cfg.kball=8;
run_mms
hrs = [16 17 18 19 20];
for h = hrs
  i = find(met.day==160 & met.hhour==h);
  printf('h%d Rg %.0f Ta %.1fC ustar %.2f | LEveg %.0f Hveg %.0f | soil heat %.0f evap %.0f G %.0f Tsfc_soil %.1fC\n', h, met.rglobal(i), met.T_air_K(i)-273.15, met.ustar(i), Veg.LE(i), Veg.H(i), soil.heat(i), soil.evap(i), soil.gsoil(i), soil.sfc_temperature(i)-273.15);
  printf('   Tair prof (C) z=1,5,10,20,30,37,46: %s\n', sprintf('%.1f ', prof.Tair_K(i,[1 5 10 20 30 37 46])-273.15));
  printf('   eair prof (kPa): %s\n', sprintf('%.2f ', prof.eair_Pa(i,[1 5 10 20 30 37 46])/1000));
  printf('   sun Tleaf top/mid/low: %.1f %.1f %.1f ; shade %.1f %.1f %.1f\n', Sun.Tsfc(i,[37 20 5])-273.15, Shade.Tsfc(i,[37 20 5])-273.15);
end
save('-v7','dbg.mat','prof','soil','Sun','Shade','met','Veg');
