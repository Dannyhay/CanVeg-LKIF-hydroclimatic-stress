set(0,'defaultfigurevisible','off');
addpath([pwd '/stubs'],'-begin');
Canveg
save('-v7','alf_out.mat','Can','met','prm');
