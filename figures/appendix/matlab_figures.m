% Generate appendix figures from the saved MATLAB solver outputs.
folder = fileparts(mfilename('fullpath'));
validation = fullfile(folder,'..','..','validation');
s = readmatrix(fullfile(validation,'matlab','slp.csv'));
p = readmatrix(fullfile(validation,'matlab','penalty_stages.csv'));
f = figure('Visible','off','Color','white','Position',[100 100 950 450]);
tiledlayout(1,2);
nexttile; plot(s(:,1),s(:,4),'-o','LineWidth',1.5); grid on;
xlabel('SLP update'); ylabel('Mass (kg)'); title('MATLAB linprog');
nexttile; loglog(p(:,1),p(:,9),'-o','LineWidth',1.5); grid on;
xlabel('Penalty parameter r'); ylabel('Maximum normalized violation'); title('MATLAB penalty stages');
set(findall(f,'Type','axes'),'Color','white','XColor','black','YColor','black','GridColor',[0.55 0.55 0.55]);
set(findall(f,'Type','text'),'Color','black');
exportgraphics(f,fullfile(folder,'matlab_history.png'),'Resolution',180); close(f);
