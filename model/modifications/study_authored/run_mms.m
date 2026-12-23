% Usage: cv_cfg.year=2012; cv_cfg.variant='base'; cv_cfg.arm='R'; cv_cfg.tag='R'; run_mms   (Morgan Monroe, hourly, Jun-Sep)
set(0,'defaultfigurevisible','off'); addpath([pwd '/stubs'],'-begin');
cv_cfg.VegType = 'MMS';
cv_cfg.laifile = 'MMS_LAI_omega_profile.csv';
cv_cfg.dijfile = 'Dij_MMS.csv';
cv_cfg.metfile = sprintf('met_mms/mms_%s_%d.csv', cv_cfg.variant, cv_cfg.year);
% soil-moisture arms (pre-registered, see prereg file)
switch cv_cfg.arm
  case 'N'   % no soil-moisture control of stomata (legacy CanVeg)
    cv_cfg.smstress = 'off';
  case 'R'   % published: Wayson et al. (2006) MMS retention curve (digitised from CanVeg2 Fig. 5) with CanVeg2's
             % MMS hydraulic-safety parameters (a = 8, psi50 = -2.35 MPa, tuned by CanVeg2 on the 2012 drought).
             % Digitised power law: psi = -1.82 MPa (theta/0.10)^-1.45, written as psi_sat at theta_sat = 0.60.
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.60,'psi_sat_MPa',-0.135,'b',1.45,'psi50',-2.35,'a',8,'KL',4e-3);
  case 'ISO'   % isohydric trait arm (addendum C): site curve, stomata close early and steeply
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.60,'psi_sat_MPa',-0.135,'b',1.45,'psi50',-1.8,'a',12,'KL',4e-3);
  case 'ANISO' % anisohydric trait arm (addendum C): site curve, stomata stay open to low potentials
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.60,'psi_sat_MPa',-0.135,'b',1.45,'psi50',-4.0,'a',3,'KL',4e-3);
  case 'ISOK1'   % exploratory: ISO with low plant conductance (K_L = 1 mmol m-2 s-1 MPa-1)
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.60,'psi_sat_MPa',-0.135,'b',1.45,'psi50',-1.8,'a',12,'KL',1e-3);
  case 'ANISOK1' % exploratory: ANISO with low plant conductance
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.60,'psi_sat_MPa',-0.135,'b',1.45,'psi50',-4.0,'a',3,'KL',1e-3);
  case 'G'   % generic: CLM/Campbell loam (Clapp & Hornberger 1978), the curve CanVeg2 found unusable at MMS
    cv_cfg.smstress = 'on';
    cv_cfg.sm = struct('theta_sat',0.451,'psi_sat_MPa',-0.478*0.0098,'b',5.39,'psi50',-2.35,'a',8,'KL',4e-3);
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
mkdir('out_mms');
save('-v7', sprintf('out_mms/%s_%s_%d.mat', cv_cfg.tag, cv_cfg.variant, cv_cfg.year), 'out');
printf('DONE %s %s %d in %.0f s\n', cv_cfg.tag, cv_cfg.variant, cv_cfg.year, cv_runtime);
