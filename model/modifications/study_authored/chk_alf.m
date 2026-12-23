load('alf_out.mat'); d=csvread('AlfMetBouldinFluxes.csv'); d=d(1:numel(Can.LE),:);
names={'LE',3;'H',4;'Rnet',6;'NEE',8};
for k=1:4
  o=d(:,names{k,2}); m=Can.(names{k,1}); ok=~isnan(o)&~isnan(m)&abs(o)<2000;
  c=corrcoef(o(ok),m(ok)); p=polyfit(o(ok),m(ok),1);
  printf('%-5s n=%d  r2=%.2f slope=%.2f  mean obs=%.1f mod=%.1f\n',names{k,1},sum(ok),c(1,2)^2,p(1),mean(o(ok)),mean(m(ok)));
end
