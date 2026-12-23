load('alf_out.mat'); % only need prm, met
Dij=csvread(prm.Dij); nn=prm.nn; rand('seed',1);
S=randn(nn,prm.jtot)*50; sf=randn(nn,1)*20; delz=rand(prm.jtot,1)*0.05; cref=290+randn(nn,1); fac=1200+randn(nn,1);
met.zL=randn(nn,1);
a=fConcMatrix_orig(S,sf,delz,Dij,met,cref,prm,fac); b=fConcMatrix(S,sf,delz,Dij,met,cref,prm,fac);
printf('max abs diff %g, max abs val %g\n', max(abs(a(:)-b(:))), max(abs(a(:))));
prm.Veg='Other'; a=fConcMatrix_orig(S,sf,delz,Dij,met,cref,prm,fac); b=fConcMatrix(S,sf,delz,Dij,met,cref,prm,fac);
printf('non-alfalfa: max abs diff %g\n', max(abs(a(:)-b(:))));
