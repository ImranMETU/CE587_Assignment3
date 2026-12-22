from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
folder=Path(__file__).resolve().parent
validation=folder.parents[2]/'HW3-validation'
with (validation/'matlab'/'penalty_history.csv').open() as f:
    rows=list(csv.reader(f))
stage=[list(map(float,row)) for row in rows if float(row[0])==0.1]
fig,ax=plt.subplots(figsize=(8,3.7),layout='constrained')
ax.semilogy([r[1] for r in stage],[r[5] for r in stage],label='Gradient norm')
ax.axhline(1e-4,color='gray',linestyle='--',label='Tolerance')
ax.set(xlabel='Accepted descent update',ylabel='Gradient norm',title='Penalty descent history, r = 0.1')
ax.grid(True,alpha=.3); ax.legend()
fig.savefig(folder/'python_history.png',dpi=180); plt.close(fig)
