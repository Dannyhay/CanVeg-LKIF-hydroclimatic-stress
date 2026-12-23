for v={'test','test2'}
load(sprintf('out_mms/R_%s_2012.mat',v{1})); o=out; d=csvread(sprintf('met_mms/mms_%s_2012.csv',v{1}));
printf('%s: DOY %d SWC %.3f\n', v{1}, d(1,1), d(1,11));
for i=[37 40 43 46 49]; printf('h%4.0f Rg %4.0f GPP %5.1f LE %4.0f H %4.0f fpsi %.2f psi_top %.2f psi_soil %.2f\n',o.hour(i),d(i,4),o.GPP(i),o.LE(i),o.H(i),o.fpsi_canopy(i),o.psi_leaf_top(i),o.psi_soil(i)); end
end
