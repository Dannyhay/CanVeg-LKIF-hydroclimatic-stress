a=load('alf_out_orig.mat'); b=load('alf_out.mat');
for f={'LE','H','NEE','Rnet','Gsoil'}; d=max(abs(a.Can.(f{1})-b.Can.(f{1}))); printf('%s maxdiff %g\n',f{1},d); end
