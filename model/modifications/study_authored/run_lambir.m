% Usage: octave --eval "cv_cfg.year=2014; cv_cfg.variant='base'; cv_cfg.arm='N'; cv_cfg.tag='x'; run_lambir"
set(0,'defaultfigurevisible','off'); addpath([pwd '/stubs'],'-begin');
cv_cfg.VegType = 'Lambir';
cv_cfg.laifile = 'Pasoh_LAI_omega_profile.csv';
cv_cfg.dijfile = 'Dij_Lambir.csv';
cv_cfg.metfile = sprintf('met/lhp_%s_%d.csv', cv_cfg.variant, cv_cfg.year);
% soil-moisture arms (pre-registered, see prereg file)
switch cv_cfg.arm
  case 'N'   % no soil-moisture control of stomata (legacy CanVeg)
    cv_cfg.smstress = 'off';
  case 'R'   % realistic: generic sandy-loam Campbell curve (Clapp & Hornberger 1978)
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.435,'psi_sat_MPa',-0.218*0.0098,'b',4.90,'psi50',-2.35,'a',8,'KL',4e-3);
  case 'S'   % sensitive: clay-loam Campbell curve, so the observed SWC range spans a real stress range
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.476,'psi_sat_MPa',-0.630*0.0098,'b',8.52,'psi50',-2.35,'a',8,'KL',4e-3);
end
tic;
Canveg
cv_runtime = toc;
out.cfg = cv_cfg; out.runtime = cv_runtime;
out.day = met.day; out.hour = met.hhour;
out.GPP = Veg.Gpp; out.LE = Can.LE; out.H = Can.H; out.NEE = Can.NEE; out.Rnet = Can.Rnet; out.Gsoil = Can.Gsoil;
out.LEveg = Veg.LE; out.gs = Veg.gs;
if exist('smf','var')
  w = prm.dff(:)'/sum(prm.dff);
  out.fpsi_canopy = sum(smf.fpsi .* w, 2);            % LAI-weighted stomatal factor
  out.fpsi_top = mean(smf.fpsi(:, end-9:end), 2);      % top 10 layers
  out.psi_leaf_top = mean(smf.psi_leaf(:, end-9:end), 2);
  out.psi_soil = smf.psi_soil;
end
mkdir('out');
save('-v7', sprintf('out/%s_%s_%d.mat', cv_cfg.tag, cv_cfg.variant, cv_cfg.year), 'out');
printf('DONE %s %s %d in %.0f s\n', cv_cfg.tag, cv_cfg.variant, cv_cfg.year, cv_runtime);
