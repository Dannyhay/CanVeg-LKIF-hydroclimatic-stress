addpath([pwd '/stubs'],'-begin'); load('alf_out.mat');
prm.npart = 360000; tic; P = DispCanveg_vec(prm, 7); toc
D0 = csvread('Dij_Alfalfa.csv'); D = P.DIJ;
printf('size shipped %dx%d, new %dx%d\n', size(D0), size(D));
c = corrcoef(D0(:), D(:)); printf('r=%.4f  sum ratio new/shipped=%.3f\n', c(1,2), sum(D(:))/sum(D0(:)));
printf('canopy-top row (layer 36) shipped mean %.3f new %.3f\n', mean(D0(36,:)), mean(D(36,:)));
printf('ground row shipped mean %.3f new %.3f\n', mean(D0(1,:)), mean(D(1,:)));
csvwrite('Dij_Alfalfa_vec.csv', D);
