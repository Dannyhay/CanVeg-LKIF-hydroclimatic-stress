function S = site_cfg(code)
% Site constants for addendum E (1 Dec 2026). Sources: FLUXNET2025 BIF (heights, LAI/PAI, texture, location);
% values marked 'assumed' are design choices documented in the manuscript methods.
switch code
  case 'GF-Guy'   % Guyaflux, tropical rainforest. BIF: HEIGHTC 35 m, PAI 6.7-7.3 (LAI-2000), clay 34 %, sand 56 %
    S = struct('name','GF-Guy','lat',5.2787,'lon',-52.9248,'tz',-3,'h',35,'dz',1,'zm',55,'LAI',6.5, ...
               'laifile','prof_GF-Guy.csv','leafangle','uniform','lleaf',0.10,'bd',1.30,'clay',0.34,'sand',0.56);
               % zm 55 m (assumed EC height); LAI 6.5 = PAI 7 minus ~0.5 wood (assumed); Pasoh lidar shape
  case 'FR-Pue'   % Puechabon, Quercus ilex coppice. Canopy ~5.5 m (assumed, site literature); BIF overstory PAI 2.4-2.5
    S = struct('name','FR-Pue','lat',43.7414,'lon',3.5958,'tz',1,'h',5.5,'dz',0.25,'zm',11,'LAI',2.5, ...
               'laifile','prof_FR-Pue.csv','leafangle','spherical','lleaf',0.04,'bd',1.40,'clay',0.35,'sand',0.15);
  case 'FI-Hyy'   % Hyytiala, Pinus sylvestris (sown 1962). Canopy ~18 m (assumed for 2001-2018), LAI 3 (one-sided, assumed)
    S = struct('name','FI-Hyy','lat',61.8474,'lon',24.2948,'tz',2,'h',18,'dz',0.5,'zm',24,'LAI',3.0, ...
               'laifile','prof_FI-Hyy.csv','leafangle','spherical','lleaf',0.02,'bd',1.20,'clay',0.05,'sand',0.60);
end
end
