from pathlib import Path
import csv
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[1]))
import ce587_hw3 as hw
val=out.parents[2]/'HW3-validation'
def matrix(path):
    return np.loadtxt(path,delimiter=',',ndmin=2)
def save(fig,name):
    fig.tight_layout();fig.savefig(out/name,dpi=180);plt.close(fig)
R=1.00573684134815; t=R/60; a=np.sqrt(25/(8*np.pi))
def mass(r,t): return 7850*np.pi*(16*r*t+.06*(r+t/2)**2)
fig,ax=plt.subplots(1,2,figsize=(9,3.5))
r=np.linspace(.8,1.3,150)
ax[0].plot(r,mass(r,t));ax[0].set(xlabel='R (m)',ylabel='Mass (kg)',title='Q1: mass at fixed thickness')
ax[1].plot(r,8*np.pi*(r-t/2)**2);ax[1].axhline(25,ls='--',color='k');ax[1].set(xlabel='R (m)',ylabel='Volume (m³)',title='Q1: capacity')
save(fig,'python_q1.png')
fig,ax=plt.subplots(figsize=(7,3.7));r=np.linspace(.98,1.04,180);tt=np.linspace(.0155,.0185,160);rr,tw=np.meshgrid(r,tt)
ax.contour(rr,tw*1000,mass(rr,tw),levels=8,colors='.65',linewidths=.7)
ax.plot(r,r/60*1000,label='Stress limit');ax.plot(r,2*(r-a)*1000,label='Volume limit');ax.plot(R,t*1000,'ko',label='Optimum');ax.set(xlabel='R (m)',ylabel='t (mm)',title='Q2: mass contours and active boundaries');ax.set_ylim(15.5,18.5);ax.legend();save(fig,'python_q2.png')
_,v,stress,strain=hw.design_values(R,t)
k=np.r_[np.zeros(6),[1-v/25,stress/210-1,strain/.001-1],hw.kkt_multipliers(R,t)]
fig,ax=plt.subplots(1,2,figsize=(8,3.4));ax[0].bar(['Volume','Stress','Strain'],k[6:9]);ax[0].set(ylabel='Normalized residual',title='Q3: constraint residuals');ax[1].bar(['Volume','Stress','Strain'],k[9:12]);ax[1].set(ylabel='Multiplier',title='Q3: original scaling');save(fig,'python_q3.png')
s=np.array([[i,*x,*hw.design_values(*x)] for i,x,_ in hw.slp_iterations()]);fig,ax=plt.subplots(1,2,figsize=(8,3.4));ax[0].plot(s[:,0],s[:,3],'-o');ax[0].set(xlabel='Update',ylabel='Mass (kg)',title='Q4: SLP');ax[1].plot(s[:,0],s[:,1],'-o',label='R (m)');ax[1].plot(s[:,0],s[:,2]*60,'-s',label='60t (m)');ax[1].set(xlabel='Update',title='Q4: design trajectory');ax[1].legend();save(fig,'python_q4.png')
p=np.array(list(hw.penalty_iterations()));fig,ax=plt.subplots(1,2,figsize=(8,3.4));ax[0].semilogx(p[:,0],p[:,4],'-o');ax[0].axhline(mass(R,t),ls='--',color='k');ax[0].set(xlabel='Penalty r',ylabel='Mass (kg)',title='Q5: stage endpoints');ax[1].loglog(p[:,0],p[:,8],'-o');ax[1].set(xlabel='Penalty r',ylabel='Positive residual',title='Q5: constraint violation');save(fig,'python_q5.png')
