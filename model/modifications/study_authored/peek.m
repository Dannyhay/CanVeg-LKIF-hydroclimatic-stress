load('out/S_test_2017.mat'); o=out;
d=csvread('met/lhp_test_2017.csv');
idx=(1:48)'+48; % day 2
printf('hour  Rg   GPP   LE    H   fpsi_can psi_leaf_top psi_soil\n');
for i=idx(1:3:end)', printf('%5.1f %5.0f %5.1f %5.0f %5.0f %6.3f %6.2f %6.2f\n', o.hour(i), d(i,4), o.GPP(i), o.LE(i), o.H(i), o.fpsi_canopy(i), o.psi_leaf_top(i), o.psi_soil(i)); end
printf('mean GPP %.2f umol, mean LE %.1f, daily ET mm %.2f\n', mean(o.GPP), mean(o.LE), mean(o.LE)*86400/2.45e6);
