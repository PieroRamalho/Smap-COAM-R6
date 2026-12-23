from design import *
from impute import series
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, MaxNLocator
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
import sys
OUT=D.parent/'artigo'
NAVY='#153348';TEAL='#04796f';GOLD='#bc511e';SILVER='#dce4e6';GREY='#667a86'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#9babb2','axes.labelcolor':NAVY,'text.color':NAVY,'xtick.color':NAVY,'ytick.color':NAVY,
    'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlesize':9,'axes.linewidth':.6,
    'xtick.major.width':.6,'ytick.major.width':.6,'pdf.fonttype':42,'legend.frameon':False})
def save(fig,n):
    fig.savefig(OUT/(n+'.pdf'),bbox_inches='tight',pad_inches=.05)
    fig.savefig(D/'tables'/(n+'.png'),dpi=155,bbox_inches='tight',pad_inches=.05)
    plt.close(fig)
def example():
    name=meta.serie.iloc[0]
    folder=D/'micro'/f'{name}_0_1_7'
    f=pd.read_csv(folder/'test.csv')
    a=pd.read_csv(folder/'choices.csv',float_precision='round_trip').set_index('model')
    c=a.loc['ZM_TS'];e=int(c.E);tau=int(c.tau);h=1
    sel=pd.read_csv(D/'folds.csv').iloc[0]
    y=series(name,0,7)[1]
    mask_all=mask(y,1,int(sel.E),int(sel.tau))&mask(y,1,int(sel.E2),int(sel.tau2))
    lib,test=[m&mask_all for m in partition(y,0,7)[-2:]]
    x,v,r,t=get(y,h,e,tau,lib);q,_,_,u=get(y,h,e,tau,test)
    idx=abs(u+1-55).argmin();day=u[idx]
    d=np.linalg.norm((link(x)-link(q[idx]))/np.maximum(link(x).std(0),1e-4),axis=1)
    w=np.exp(-2*c.theta*d/d.mean());a0=np.exp2(-abs(t-day)/c.H)
    num=np.load(folder/'forecast.npz')
    assert abs((w@a0)**2/np.sum((w*a0)**2)-num['ZM_TS_m'][idx])<1e-7
    fig,axes=plt.subplots(2,2,figsize=(6.65,4.25),layout='constrained',height_ratios=[1,1.1])
    ax=axes[0,0]
    ax.plot(np.arange(1,day+2),y[0,:day+1],color=GREY,lw=1.)
    tt=day-tau*np.arange(e)
    ax.scatter(tt+1,y[0,tt],s=32,c=GOLD,edgecolor='white',zorder=4)
    ax.set(title='A   Observed history and delay coordinates',xlabel='Issue day',ylabel='Relative abundance')
    ax.set_ylim(-.04,1.04);ax.set_xlim(1,day+3);ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    ax=axes[0,1]
    ax.scatter(d/d.mean(),w,s=6,color=TEAL,alpha=.4,lw=0)
    ax.set(title='B   The state kernel',xlabel='Distance / mean distance',ylabel='Weight')
    ax.text(.94,.85,fr'$E={e},\ \tau={tau},\ \theta={c.theta:.2f}$',ha='right',transform=ax.transAxes)
    ax=axes[1,0]
    for j,(val,col,tag) in enumerate([(w,TEAL,'State'),(a0,GREY,'Time'),(w*a0,GOLD,'Both')]):
        block=np.bincount(t+1,val,minlength=111)/val.sum()*100
        ax.plot(np.arange(1,111),block[1:],lw=1.05,label=f'{tag}, m = {val.sum()**2/(val@val):.0f}',color=col)
    ax.set(title='C   Library weight by day',xlabel='Library day',ylabel='Weight (%)',xlim=(0,110))
    ax.legend(fontsize=6.5,loc='upper right',handlelength=1.25,handletextpad=.4)
    ax=axes[1,1]
    z=np.linspace(0,1,1001)
    for label,col,text,style in [('Z_GLOBAL',GREY,'Global AR','--'),('Z_TS',TEAL,'Local AR','-'),('ZM_TS',GOLD,'Local with residual','-')]:
        p,m,phi=[num[label+'_'+k][idx] for k in ('p','mu','phi')]
        F=p+(1-p)*betainc(m*phi,(1-m)*phi,z)
        ax.plot(z,F,color=col,lw=1.45,label=text,ls=style)
        ax.plot([0,0],[0,p],color=col,lw=1.45,ls=style)
    ax.set(title='D   Predictive distributions',xlabel='Next-day abundance',ylabel='Cumulative probability',xlim=(-.015,1.01),ylim=(-.02,1.04))
    ax.legend(fontsize=6.6,loc='upper left',handlelength=1.4,handletextpad=.35)
    save(fig,'neighbourhood')
    pd.DataFrame([dict(serie=name,day=day+1,E=e,tau=tau,theta=c.theta,H=c.H,m=num['ZM_TS_m'][idx])]).to_csv(D/'tables/example.csv',index=False)
def contrast():
    x=pd.read_csv(D/'tables/series.csv')
    x=x[(x.k==7)&(x['sub']=='all')]
    pairs=[('SMAP','SMAPLIN','State in the classical S-map'),('Z_TIME','Z_GLOBAL','Time in ZIB–AR'),('Z_TS','Z_TIME','State after time'),('ZM_GLOBAL','Z_GLOBAL','MA in the global model'),('ZM_TS','Z_TS','MA in the local model'),('ZM_TS','ZM_TIME','State after time and MA'),('ZM_TS','SMAP','Local MA vs classical S-map')]
    fig,axes=plt.subplots(1,3,figsize=(6.7,3.0),sharey=True,layout='constrained')
    for ax,h in zip(axes,(1,3,7)):
        ax.axvline(0,c=GREY,lw=.8,zorder=-2)
        for j,(a,b,label) in enumerate(pairs):
            v=x[(x['first']==a)&(x['second']==b)&(x.h==h)].pct
            assert len(v)==45
            lo,med,hi=np.quantile(v,[.25,.50,.75]);c=TEAL if med<0 else GOLD
            ax.plot([lo,hi],[j,j],lw=2.2,c=c,solid_capstyle='round')
            ax.scatter(med,j,c=c,s=28,edgecolor='white',lw=.6,zorder=5)
        ax.set_title(str(h)+' day'+'s'*(h!=1))
        ax.set_yticks(range(len(pairs)),[p[-1] for p in pairs])
        ax.set_ylim(len(pairs)-.5,-.5);ax.grid(axis='y',c=SILVER,lw=.5,zorder=-3);ax.set_axisbelow(True)
        ax.tick_params(axis='y',length=0);ax.spines['left'].set_visible(False)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
    v=np.array([ax.get_xlim() for ax in axes])
    for ax in axes:ax.set_xlim(v.min(),v.max())
    fig.supxlabel('Change in mean CRPS by target series (%)',fontsize=8)
    save(fig,'micro_effects')
def panels():
    df=pd.read_csv(D/'simulation/test.csv')
    m=df[(df.serie=='M')&(df.k==7)].groupby('fold').mean(numeric_only=True)
    fig,axs=plt.subplots(1,2,figsize=(6.5,2.8),layout='constrained')
    for ax,y,label in zip(axs, ['B_LOCAL','BM_LOCAL'],['A   State only','B   State and residual']):
        u=100*(m[y]/m.B_GLOBAL-1)
        v=100*(m[y]/m.BM_GLOBAL-1)
        ax.axhline(0,color=GREY,lw=.8);ax.axvline(0,color=GREY,lw=.8)
        ax.scatter(u,v,c=np.where((u<0)&(v>0),GOLD,TEAL),edgecolor='white',lw=.45,s=24)
        ax.set_title(label)
        ax.set_xlabel('Change vs global AR (%)')
        ax.set_ylabel('Change vs global ARMA (%)')
    save(fig,'omitted')
if __name__=='__main__':
    (D/'tables').mkdir(exist_ok=True)
    for cmd in sys.argv[1:] or ['example','contrast','panels']:
        {'example':example,'contrast':contrast,'panels':panels}[cmd]()

