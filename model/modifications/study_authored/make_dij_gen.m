% Usage: code='FR-Pue'; make_dij_gen
addpath([pwd '/stubs'],'-begin');
cfg.metfile='none'; cfg.site = site_cfg(code); cfg.dijfile='none';
prm = parameter_GEN(cfg);
printf('%s layers %d, LAI %.2f, atmos layers %d, dz %.2f dht_atmos %.2f\n', code, prm.jtot, prm.LAI, prm.nlayers_atmos, prm.dht_canopy, prm.dht_atmos);
prm.npart = 300000; tic; P = DispCanveg_vec(prm, 2026); toc
csvwrite(sprintf('Dij_%s.csv', code), P.DIJ); printf('Dij %dx%d, sum %.1f\n', size(P.DIJ), sum(P.DIJ(:)));
