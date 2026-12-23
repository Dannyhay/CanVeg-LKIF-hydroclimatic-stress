function [smf] = fSMStress(Sun, Shade, quantum, met, prm, iter)
% Soil-moisture control of stomata, CanVeg2-style (Beland et al. 2026, Eqs 5-6), added 17 Nov 2026.
%   psi_soil  : Campbell (1974) retention, psi = psi_sat (theta/theta_sat)^-b     [MPa]
%   psi_leaf  : psi_soil - rho g h - E / K_L  (Eq 5), per canopy layer             [MPa]
%   fpsi      : (1 + (psi_leaf/psi50)^a)^-1  (Christoffersen et al. 2016; Eq 6)
% E is the layer-mean transpiration per leaf area from the previous iteration (zero on the first).
% fpsi scales the Ball-Berry slope (kball) only; the residual conductance (bprime) is unchanged.
  sm   = prm.sm;
  nn   = numel(met.soilmoisture);
  jtot = double(prm.jtot);
  if isfield(met,"smroot"), th0 = met.smroot(:); else, th0 = met.soilmoisture(:); end
  theta = min(max(th0, 0.02), sm.theta_sat);
  psi_soil = sm.psi_sat_MPa .* (theta ./ sm.theta_sat) .^ (-sm.b);       % nn x 1, negative
  z = double(prm.zht(1:jtot))';                                          % 1 x jtot, m
  grav = 0.0098 .* z;                                                    % MPa (rho g h)
  if iter > 1
    LEl = quantum.prob_beam(:,1:jtot) .* Sun.LE + quantum.prob_shade(:,1:jtot) .* Shade.LE;  % W m-2 leaf
    E = max(LEl, 0) ./ (met.llambda(:) .* 0.01802);                     % mol m-2 s-1
  else
    E = zeros(nn, jtot);
  end
  psi_leaf = psi_soil - grav - E ./ sm.KL;                               % nn x jtot
  fpsi = 1 ./ (1 + (max(psi_leaf,-50) ./ sm.psi50) .^ sm.a);
  smf.psi_soil = psi_soil; smf.psi_leaf = psi_leaf; smf.fpsi = fpsi;
end
