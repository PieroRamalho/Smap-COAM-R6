"""Check central coverage for unpenalised strategies by the stored fitted distributions."""
from evaluate import *
def main():
    out=[]
    active=read(O/'unpenalised.csv').groupby(['serie','fold','h']).model.first()
    for k,policy in active.items():
        d=D/'micro'/f'{k[0]}_{k[1]}_{k[2]}_7'
        df=read(d/'test.csv');pred=np.load(d/'forecast.npz')
        for code,name in [(policy,'FREE'),('Z_TS','J'),('ZM_TS','Jr')]:
            p,mu,phi=[pred[code+'_'+key] for key in ('p','mu','phi')]
            q=betaincinv(mu*phi,(1-mu)*phi,np.clip((np.array([.05,.95])[:,None]-p)/np.maximum(1e-15,1-p),0,1))
            assert np.isfinite(q).all()
            # Neither beta nor ZIB has a unit atom. Inverting close to 1 can round up.
            covered=((df.y>=q[0])&(df.y<=q[1])&(df.y<1)).sum()
            out.append([*k,name,covered,len(df)])
    a=pd.DataFrame(out,columns=['serie','fold','h','model','cover','n'])
    g=a.groupby(['model','h','serie'])[['cover','n']].sum()
    g['pct']=100*g.cover/g.n
    g.to_csv(O/'cover_free.csv')
    print(g.groupby(['model','h']).pct.median().unstack().round(3))
if __name__=='__main__':main()

