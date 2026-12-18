"""Independent aggregation implementation using CSV, statistics.median and math.fsum.
Checks counts, keys, means and signed changes. Does not reestimate any prediction.
"""
from pathlib import Path
from statistics import median
from math import fsum,isclose
import csv
from collections import defaultdict
import zipfile,io
HERE=Path(__file__).parent
CODE=HERE.parents[1]/'entrega'/'codigo'
def read(p):
    with p.open(encoding='utf8',newline='') as f:yield from csv.DictReader(f)
def pairs(rows,j='J',t='T'):
    out={}
    for r in rows:
        s,f,k,d=r['serie'],int(r['fold']),int(r['rep']),int(r.get('day',r.get('origin')))
        key=s,f,k,d
        assert key not in out and f+1==k
        out[key]=tuple(float(r[c]) for c in (('y' if 'y' in r else 'target'),j,t))
    return out
def archive():
    p=HERE/'history.zip'
    with zipfile.ZipFile(p) as z:
        for n in z.namelist():
            if '/reajuste-v1/' in n and '_X_' in n and n.endswith('.csv'):
                yield from csv.DictReader(io.StringIO(z.read(n).decode('utf8')))
def actual():return [r for r in read(CODE/'micro/test.csv') if r['h']=='1' and r['k']=='7']
def summary(d,keys):
    grouped=defaultdict(list)
    for k in keys:grouped[k[0]].append(k)
    ratio=[]
    for s,items in grouped.items():
        j=fsum(d[k][1] for k in items);t=fsum(d[k][2] for k in items)
        if t>0:ratio.append(100*(j/t-1.))
    return {'n':len(keys),'J':fsum(d[k][1] for k in keys)/len(keys),'T':fsum(d[k][2] for k in keys)/len(keys),'den':len(ratio),'win':sum(r<0 for r in ratio),'median':median(ratio)}
def compare(d,keys,row):
    for name,val in summary(d,keys).items():
        assert isclose(val,float(row[name]),abs_tol=1.e-11,rel_tol=0.),(name,val,row[name])
def main():
    a=actual()
    base=pairs(a,'Z_TS','Z_TIME')
    g=pairs(archive(),'TIMESTATE_zib','TIME_zib')
    oldgrid=pairs(read(HERE/'eps_grid.csv'))
    newgrid=pairs(read(HERE/'new_grid_matched.csv'))
    time=list(read(HERE/'time_pred.csv'))
    ext=pairs([{**r,'J':'0.'} for r in time])
    choose={(r['serie'],int(r['fold']),int(r['rep']),int(r['day'])) for r in time if r['Jtake']=='True'}
    data={'new':base,'older':g,'new_grid':newgrid,'eps_grid':oldgrid}
    for variant in ['eps','tau','clip','legacy']:data[variant]=pairs(read(HERE/(variant+'_pred.csv')))
    data['time']={k:(y,base[k][1],t) for k,(y,j,t) in ext.items()}
    data['timeBoth']={k:(y,t if k in choose else base[k][1],t) for k,(y,j,t) in ext.items()}
    common=set(base)&set(g)
    assert len(common)==10380 and len(base)==13556
    for d in data.values():
        assert max(abs(base[k][0]-d[k][0]) for k in set(base)&set(d))<1e-12
    count=0
    for row in read(HERE/'comparisons.csv'):
        if row['arm'] not in data:continue
        d=data[row['arm']]
        if row['set']=='own':keys=d.keys()
        elif row['set']=='cutoffs':keys=common
        elif row['set']=='tau_vs_all':keys=set(base)&set(data['tau'])
        else:continue
        compare(d,keys,row);count+=1
    for row in read(HERE/'memory.csv'):
        if row['limits']=='main':d=pairs(a,'ZM_TS','ZM_TIME');arm=base
        else:d=pairs(read(HERE/'ma_pred.csv'));arm=data['eps']
        if row['ref']=='J':d={k:(y,j,arm[k][1]) for k,(y,j,t) in d.items()}
        assert set(d)==set(base)
        compare(d,d.keys(),row);count+=1
    print(count,'rows independently reaggregated. All checks passed.')
if __name__=='__main__':main()

