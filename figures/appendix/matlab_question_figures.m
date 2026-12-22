% Plot analytical equations and saved MATLAB solver outputs.
folder=fileparts(mfilename('fullpath'));
validation=fullfile(folder,'..','..','validation');
R=1.00573684134815; t=R/60; a=sqrt(25/(8*pi));
mass=@(r,w) 7850*pi.*(16.*r.*w+0.06.*(r+w./2).^2);
f=figure('Visible','off','Color','white','Position',[100 100 900 400]); tiledlayout(1,2);
r=linspace(.8,1.3,150); nexttile; plot(r,mass(r,t)); grid on; xlabel('R (m)'); ylabel('Mass (kg)'); title('Q1 mass at fixed thickness');
nexttile; plot(r,8*pi*(r-t/2).^2); yline(25,'--'); grid on; xlabel('R (m)'); ylabel('Volume (m^3)'); title('Q1 capacity'); saveplot(f,folder,'matlab_q1.png');
f=figure('Visible','off','Color','white','Position',[100 100 800 430]);
r=linspace(.98,1.04,150); w=linspace(.0155,.0185,150); [rr,ww]=meshgrid(r,w);
contour(rr,ww*1000,mass(rr,ww),8); hold on; plot(r,r/60*1000,'LineWidth',1.5); plot(r,2*(r-a)*1000,'LineWidth',1.5); plot(R,t*1000,'ko'); ylim([15.5 18.5]); grid on; xlabel('R (m)'); ylabel('t (mm)'); title('Q2 mass contours and boundaries'); saveplot(f,folder,'matlab_q2.png');
k=readmatrix(fullfile(validation,'matlab','graphical_kkt.csv'));
f=figure('Visible','off','Color','white','Position',[100 100 800 380]); tiledlayout(1,2); nexttile; bar(k(7:9)); xticklabels({'Volume','Stress','Strain'}); title('Q3 normalized residuals'); grid on;
nexttile; bar(k(10:12)); xticklabels({'Volume','Stress','Strain'}); title('Q3 multipliers'); grid on; saveplot(f,folder,'matlab_q3.png');
s=readmatrix(fullfile(validation,'matlab','slp.csv'));
f=figure('Visible','off','Color','white','Position',[100 100 800 380]); tiledlayout(1,2); nexttile; plot(s(:,1),s(:,4),'-o'); xlabel('Update'); ylabel('Mass (kg)'); title('Q4 linprog'); grid on;
nexttile; plot(s(:,1),s(:,2),'-o',s(:,1),60*s(:,3),'-s'); xlabel('Update'); ylabel('Length (m)'); legend('R','60t'); title('Q4 design trajectory'); grid on; saveplot(f,folder,'matlab_q4.png');
p=readmatrix(fullfile(validation,'matlab','penalty_stages.csv'));
f=figure('Visible','off','Color','white','Position',[100 100 800 380]); tiledlayout(1,2); nexttile; semilogx(p(:,1),p(:,5),'-o'); yline(mass(R,t),'--'); xlabel('r'); ylabel('Mass (kg)'); title('Q5 penalty stages'); grid on;
nexttile; loglog(p(:,1),p(:,9),'-o'); xlabel('r'); ylabel('Positive residual'); grid on; title('Q5 feasibility'); saveplot(f,folder,'matlab_q5.png');
function saveplot(f,folder,name)
set(findall(f,'Type','axes'),'Color','white','XColor','black','YColor','black','GridColor',[.55 .55 .55]);
set(findall(f,'Type','text'),'Color','black');
exportgraphics(f,fullfile(folder,name),'Resolution',180); close(f);
end
