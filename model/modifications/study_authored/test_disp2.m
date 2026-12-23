addpath([pwd '/stubs'],'-begin'); load('alf_out.mat');
prm.npart = 7200; rand('seed',1); randn('seed',1);
pkg list;
tic; P0 = DispCanveg_v2a(prm); toc
P1 = DispCanveg_vec(prm, 11); prm.npart=360000; P2 = DispCanveg_vec(prm, 12);
D0=csvread('Dij_Alfalfa.csv');
printf('sum: orig(7200)=%.1f vec(7200)=%.1f vec(360k)=%.1f shipped=%.1f\n', sum(P0.DIJ(:)), sum(P1.DIJ(:)), sum(P2.DIJ(:)), sum(D0(:)));
c=corrcoef(P0.DIJ(:),P2.DIJ(:)); printf('r orig vs vec360k %.3f\n',c(1,2));
