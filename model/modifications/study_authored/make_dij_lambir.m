addpath([pwd '/stubs'],'-begin');
cfg.metfile='none'; cfg.laifile='Pasoh_LAI_omega_profile.csv'; cfg.dijfile='Dij_Lambir.csv';
prm = parameter_Lambir(cfg);
printf('layers %d, LAI %.2f, atmos layers %d, dht_canopy %.2f dht_atmos %.2f\n', prm.jtot, prm.LAI, prm.nlayers_atmos, prm.dht_canopy, prm.dht_atmos);
prm.npart = 1000000; tic; P = DispCanveg_vec(prm, 2026); toc
csvwrite('Dij_Lambir.csv', P.DIJ); printf('Dij %dx%d, sum %.1f\n', size(P.DIJ), sum(P.DIJ(:)));
