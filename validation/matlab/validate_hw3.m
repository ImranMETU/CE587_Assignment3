% CE587 validation. R and t are in metres; stress and E are in MPa.
here=fileparts(mfilename('fullpath'));
diary(fullfile(here,'solver.log'))
disp(version); disp(ver('optim'))
D=[1;1/60]; m0=10*7850*2*pi*8/60;
tol=1e-10;
opts=optimoptions('fmincon','Algorithm','sqp','Display','iter-detailed', ...
    'SpecifyObjectiveGradient',true,'SpecifyConstraintGradient',true, ...
    'ConstraintTolerance',tol,'OptimalityTolerance',tol,'StepTolerance',1e-12, ...
    'MaxIterations',200,'MaxFunctionEvaluations',2000);
starts=[1.5 .018; .1 .001]; % Part D and E starts, respectively
solutions=zeros(2,11);
solverMetrics=zeros(2,5);
for run=1:size(starts,1)
    [x,~,flag,out,lambda]=fmincon(@(x)objective(x,D,m0),starts(run,:)'./D,[],[],[],[], ...
        [.1;.001]./D,[2;.04]./D,@(x)constraints(x,D),opts);
    z=D.*x; [y,g]=vessel(z);
    solutions(run,:)=[run,z',y',g',flag];
    solverMetrics(run,:)=[run,flag,out.iterations,out.firstorderopt,out.constrviolation];
    fprintf('Start %d: exit flag %d, iterations %d, first-order optimality %.16g\n', ...
        run,flag,out.iterations,out.firstorderopt);
    disp(opts); disp(lambda)
    assert(flag>0 && max(g)<1e-9)
end
names={'start','R_m','t_m','mass_kg','volume_m3','stress_MPa','strain','gV','gS','gE','exitflag'};
writetable(array2table(solutions,'VariableNames',names),fullfile(here,'fmincon.csv'))

writetable(array2table(solverMetrics,'VariableNames', ...
    {'start','exitflag','iterations','first_order_optimality','constraint_violation'}), ...
    fullfile(here,'fmincon_diagnostics.csv'))
save(fullfile(here,'solver_settings.mat'),'opts','starts','D','m0');

% Graphical intersection and raw-constraint KKT multipliers.
R=sqrt(25/(8*pi))/(1-1/120); z=[R;R/60];
[y,g,dm,J]=vessel(z);
mult=-(J(:,1:2)*diag([25 210]))\dm;
writematrix([z',y',g',mult',0],fullfile(here,'graphical_kkt.csv'))

% Part D: solve each unscaled linearization using Optimization Toolbox.
z=starts(1,:)'; slp=[];
lp=optimoptions('linprog','Display','none','ConstraintTolerance',1e-10);
for k=0:8
    [y,g,dm,J]=vessel(z);
    if k==0, step=NaN; end
    slp(end+1,:)=[k,z',y',g',step]; %#ok<SAGROW>
    if k>0 && step<=1e-2 && max(g)<=1e-12, break; end
    [dz,~,flag]=linprog(dm,J',-g,[],[],[-.5;-.01],[.5;.01],lp);
    assert(flag>0)
    step=max(abs(dz./z)); z=z+dz;
end
writematrix(slp,fullfile(here,'slp.csv'))

% Part E: scaled steepest descent with Armijo, matching the report.
x=starts(2,:)'./D; stages=[]; history=[];
for stage=0:6
    weight=.1*10^stage;
    for k=0:200
        [f,d]=penalty(x,D,m0,weight);
        gn=norm(d);
        history(end+1,:)=[weight,k,(D.*x)',f,gn]; %#ok<SAGROW>
        if gn<=1e-4 || k==200, break; end
        alpha=1;
        while penalty(x-alpha*d,D,m0,weight)>f-1e-4*alpha*gn^2
            alpha=alpha/2;
            assert(alpha>1e-15)
        end
        x=x-alpha*d;
    end
    z=D.*x; [y,g]=vessel(z); violation=max([0;g]);
    stages(end+1,:)=[weight,k,z',y',violation,gn]; %#ok<SAGROW>
    if violation<=1e-4 && gn<=1e-4, break; end
end
writematrix(stages,fullfile(here,'penalty_stages.csv'))
writematrix(history,fullfile(here,'penalty_history.csv'))
disp(stages)
diary off

function [f,d]=objective(x,D,m0)
[y,~,dm]=vessel(D.*x); f=y(1)/m0; d=D.*dm/m0;
end

function [g,h,J,H]=constraints(x,D)
[~,g,~,j]=vessel(D.*x); h=[]; J=D.*j; H=[];
end

function [f,d]=penalty(x,D,m0,weight)
z=D.*x;
if z(2)<=0 || z(1)<=z(2)/2
    f=Inf; d=[]; return
end
[y,g,dm,J]=vessel(z); v=max(0,g);
f=y(1)/m0+weight*(v'*v);
d=D.*(dm/m0+2*weight*J*v);
end

function [y,g,dm,J]=vessel(z)
R=z(1); t=z(2); a=R-t/2; b=R+t/2;
C=7850*pi; mass=C*(16*R*t+.06*b^2); V=8*pi*a^2;
s=3.5*R/t; e=s*1.7/420000;
y=[mass;V;s;e]; g=[1-V/25;s/210-1;e/.001-1];
dm=C*[16*t+.12*b;16*R+.06*b];
ds=[3.5/t;-s/t]; J=[(-16*pi*a/25)*[1;-.5],ds/210,ds*(1.7/420000/.001)];
end

