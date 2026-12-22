from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
v=out.parents[1]/'validation'/'ansys'
m=np.genfromtxt(v/'mechanical_quality_comparison.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
fig,ax=plt.subplots(1,2,figsize=(8,3.5),layout='constrained')
x=[2,4,8]
ax[0].plot(x,m['mid_hoop_MPa'],'-o'); ax[0].axhline(210,ls='--',color='k',label='HW3 membrane'); ax[0].set(xlabel='Elements through wall',ylabel='Hoop stress (MPa)',title='ANSYS midspan');ax[0].legend()
ax[1].plot(x,m['end_max_nodal_hoop_MPa'],'-o');ax[1].set(xlabel='Elements through wall',ylabel='Hoop stress (MPa)',title='End-region nodal peak')
for a in ax:a.grid(alpha=.3)
fig.savefig(out/'ansys_mesh.png',dpi=180);plt.close(fig)
d=np.genfromtxt(v/'evidence/quality8/midspan.csv',delimiter=',',names=True)
fig,ax=plt.subplots(1,2,figsize=(8,3.5),layout='constrained')
ax[0].plot((d['r']-d['r'][0])*1000,d['hoop_pa']/1e6,'-o');ax[0].axhline(210,ls='--',color='k');ax[0].set(xlabel='Distance from inner wall (mm)',ylabel='Hoop stress (MPa)',title='ANSYS through-wall stress')
ax[1].plot((d['r']-d['r'][0])*1000,d['hoop_strain'],'-o');ax[1].axhline(.00085,ls='--',color='k');ax[1].set(xlabel='Distance from inner wall (mm)',ylabel='Hoop strain',title='ANSYS through-wall strain')
for a in ax:a.grid(alpha=.3)
fig.savefig(out/'ansys_wall.png',dpi=180);plt.close(fig)
