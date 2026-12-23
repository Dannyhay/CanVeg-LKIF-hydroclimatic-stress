set(0,'defaultfigurevisible','off'); addpath([pwd '/stubs'],'-begin');
profile on; Canveg; profile off; p=profile('info');
[~,i]=sort([p.FunctionTable.TotalTime],'descend');
for k=i(1:12), printf('%-40s %8.1f s %d calls\n',p.FunctionTable(k).FunctionName,p.FunctionTable(k).TotalTime,p.FunctionTable(k).NumCalls); end
