% Usage: cv_cfg.site_code='FR-Pue'; cv_cfg.year=2016; cv_cfg.variant='base'; cv_cfg.arm='R'; cv_cfg.tag='R'; run_gen
set(0,'defaultfigurevisible','off'); addpath([pwd '/stubs'],'-begin');
cv_cfg.VegType = 'GEN';
cv_cfg.site = site_cfg(cv_cfg.site_code);
cv_cfg.dijfile = sprintf('Dij_%s.csv', cv_cfg.site_code);
cv_cfg.metfile = sprintf('met_s5/%s_%s_%d.csv', cv_cfg.site_code, cv_cfg.variant, cv_cfg.year);
anc = jsondecode(fileread('met_s5/anchors.json')); A = anc.(strrep(cv_cfg.site_code,'-','_'));
if ~isfield(cv_cfg,'vcopt'), cal = jsondecode(fileread('met_s5/calibration.json')); C = cal.(strrep(cv_cfg.site_code,'-','_'));
  cv_cfg.vcopt = C.vcopt; cv_cfg.kball = C.kball; end
switch cv_cfg.arm
  case 'N'
    cv_cfg.smstress = 'off';
  case 'R'   % Campbell curve anchored to the site SM record: psi(theta_1%) = moderate literature-scale anchor
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',A.theta_s,'psi_sat_MPa',-0.002,'b',A.b_R,'psi50',-2.35,'a',8,'KL',4e-3);
  case 'S'   % same, severe anchor
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',A.theta_s,'psi_sat_MPa',-0.002,'b',A.b_S,'psi50',-2.35,'a',8,'KL',4e-3);
end
tic; Canveg; cv_runtime = toc;
out.cfg = cv_cfg; out.runtime = cv_runtime;
out.day = met.day; out.hour = met.hhour;
out.GPP = Veg.Gpp; out.LE = Can.LE; out.H = Can.H; out.NEE = Can.NEE; out.Rnet = Can.Rnet; out.Gsoil = Can.Gsoil;
out.LEveg = Veg.LE;
if exist('smf','var')
  w = prm.dff(:)'/sum(prm.dff);
  out.fpsi_canopy = sum(smf.fpsi .* w, 2); out.psi_soil = smf.psi_soil;
  ntop = max(1, round(numel(w)/4)); out.psi_leaf_top = mean(smf.psi_leaf(:, end-ntop+1:end), 2);
end
mkdir('out_s5');
save('-v7', sprintf('out_s5/%s_%s_%s_%d.mat', cv_cfg.site_code, cv_cfg.tag, cv_cfg.variant, cv_cfg.year), 'out');
printf('DONE %s %s %s %d in %.0f s\n', cv_cfg.site_code, cv_cfg.tag, cv_cfg.variant, cv_cfg.year, cv_runtime);
