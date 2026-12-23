addpath([pwd '/stubs'],'-begin');
load('alf_out.mat'); prm.nn=3000; rand('seed',3); randn('seed',3);
nn=prm.nn; J=double(prm.jtot);
I=rand(nn,J)*1800; I(1:500,:)=0; I(501:900,:)=rand(400,J)*30;
cca=390+20*rand(nn,J); Tlk=288+20*rand(nn,J); rb=0.5+rand(nn,J)*2; % rb in s/m? use plausible small
P=100+2*rand(nn,1); ea=800+1500*rand(nn,J);
for kb = {9.5, 9.5*rand(nn,J)}
 prm.kball=kb{1};
 a=fLeafPsHypoMatrix_orig(I,cca,Tlk,rb,P,ea,prm); b=fLeafPsHypoMatrix(I,cca,Tlk,rb,P,ea,prm);
 for f={'aphoto','gs_m_s','gs_co2','ci','rd'}; d=max(abs(a.(f{1})(:)-b.(f{1})(:))); printf('%s maxdiff %g (max %g)\n',f{1},d,max(abs(a.(f{1})(:)))); end
end
