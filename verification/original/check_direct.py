"""Independent check of the archived direct energy runs. No imports from the fitting code."""
import os
for var in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[var] = "1"

import hashlib
from math import fsum
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import betainc, betaln, expit, logit, digamma, ndtr, polygamma, roots_legendre
from scipy.linalg import solve_banded
from scipy.optimize import minimize
from scipy.spatial.distance import cdist

BASE = Path(__file__).resolve().parent
V = BASE / "energy_v2"
GRID = [i/10 for i in range(21)] + [2.5, 3., 4., 5., 6., 8., 10.]
nodes, weights = roots_legendre(64)
nodes = nodes / 2. + .5
weights = weights / 2.
out = {}


def read(p):
    return pd.read_csv(p, float_precision='round_trip')


def delta(tag, left, right, tol):
    diff = float(np.max(np.abs(np.asarray(left)-np.asarray(right))))
    if not diff < tol:
        raise ValueError((tag,diff,tol))
    out[tag] = max(out.get(tag,0.),diff)


def integral(y,mu,sd,ab=None):
    """Split around the location scale to resolve very narrow distributions."""
    y,mu,sd = np.broadcast_arrays(y,mu,sd)
    if ab is None:
        def F(x):
            return ndtr((x-mu[:,None])/sd[:,None])
    else:
        a,b = ab
        def F(x):
            return betainc(a[:,None],b[:,None],x)
    knots = np.sort(np.clip(np.stack([np.zeros_like(y), y, mu-10.*sd, mu, mu+10.*sd,
                                     np.ones_like(y)]),0,1),axis=0)
    ans = np.zeros_like(y)
    for u,v in zip(knots,knots[1:]):
        x = u[:,None]+(v-u)[:,None]*nodes
        ans += (v-u)*(((F(x)-(u[:,None]>=y[:,None]))**2)@weights)
    return ans


def beta_check(y,mu,phi,stored):
    sd = np.sqrt(mu*(1.-mu)/(phi+1.))
    check = integral(y,mu,sd,(mu*phi,(1.-mu)*phi))
    delta('beta_quad', check,stored,2e-9)


def data(monthly):
    file = BASE/'ear.csv'
    assert hashlib.sha256(file.read_bytes()).hexdigest() == 'b5e2f287132a502c34574b2101e665ec348ea500be7d98e4cea5e1ef915356e8'
    f = read(file)
    days = pd.date_range("2000-01-01","2026-10-12")
    assert (f.data == days.strftime('%Y-%m-%d')).all() and f.ear.between(0.,100.).all()
    if not monthly:
        return days, f.ear.to_numpy()/100.
    groups = f.groupby(days.to_period('M'))
    pairs = [(p.end_time.normalize(),fsum(g.ear)/(100.*len(g))) for p,g in groups if len(g)==p.days_in_month]
    assert pairs[0][0]==pd.Timestamp('2000-01-31') and pairs[-1][0]==pd.Timestamp('2026-09-30')
    return pd.DatetimeIndex([d for d,_ in pairs]), np.asarray([y for _,y in pairs])


def splits(dates,h):
    t = np.arange(len(dates)-h)
    if h==1:
        a,b = pd.Timestamp('2015-12-31'),pd.Timestamp('2018-12-31')
    else:
        t = t[dates[t].dayofweek==0]
        a,b = pd.Timestamp('2018-01-01'),pd.Timestamp('2019-01-01')
    return (t[dates[t+h]<=a],t[(dates[t]>=a)&(dates[t+h]<=b)],
            t[dates[t+h]<=b],t[dates[t]>=b])


def design(y,rows,e,tau):
    return np.column_stack([y[rows-i*tau] for i in range(e)])


def screening(folder,h,y,part):
    screen = read(folder/'screen.csv')
    train,val = part[:2]
    reconstructed = []
    for tau in ([1,2,3] if h==1 else [1,7,15,30]):
        for e in range(1 if tau==1 else 2,21):
            span = (e-1)*tau
            t = train[train>=span]
            v = val[val>=span]
            if len(t)<max(e+4,.8*len(train)) or len(v)<.8*len(val):
                continue
            x,a = design(y,t,e,tau),design(y,v,e,tau)
            z,b = y[t+h],y[v+h]
            weights = np.linalg.lstsq(np.c_[np.ones(len(x)),x],z,rcond=None)[0]
            pred = weights[0]+a@weights[1:]
            sd = np.sqrt(np.mean((z-weights[0]-x@weights[1:])**2))
            loss = integral(b,pred,sd).mean()
            neighbors = []
            for row in a:
                d = np.linalg.norm(x-row,axis=1)
                idx = np.lexsort((t,d))[:e+1]
                neighbors.append(np.average(z[idx],weights=np.exp(-d[idx]/max(d[idx[0]],1e-12))))
            rho = np.corrcoef(neighbors,b)[0,1]
            q = screen.loc[(screen.E==e)&(screen.tau==tau)]
            assert len(q)==1
            delta('screen_crps',loss,q.loss.iloc[0],1e-10)
            delta('simplex_rho',rho,q.rho.iloc[0],1e-10)
            reconstructed.append((loss,e,tau))
    assert len(reconstructed)==len(screen)
    best = [(e,tau) for _,e,tau in sorted(reconstructed)[:2]]
    assert best==list(screen.loc[screen.finalist==1,['E','tau']].itertuples(index=False,name=None))
    return best, len(screen)


def benchmark(y,h,rows,idx):
    e,tau = idx
    def predict(train,test,theta):
        x,q = design(y,train,e,tau),design(y,test,e,tau)
        d = cdist(q,x)
        z = y[train+h]
        X = np.c_[np.ones(len(x)),x]
        Q = np.c_[np.ones(len(q)),q]
        mu,sd = [],[]
        for r,dist in zip(Q,d):
            w = np.exp(-theta*(dist-dist.min())/dist.mean())
            # Explicit row multiplication and weighted least squares via SVD.
            b = np.linalg.lstsq(X*w[:,None],z*w,rcond=1.e-6)[0]
            mu.append(r@b)
            sd.append(np.linalg.norm(w*(z-X@b))/np.linalg.norm(w))
        return integral(y[test+h],mu,sd)
    theta = min(GRID,key=lambda k:predict(*rows[:2],k).mean())
    return theta,predict(*rows[2:],theta),predict(*rows[2:],0.)


def beta_scores(z,eta,lp):
    precision = np.exp(lp)
    eta_safe = np.clip(eta,-20.,20.)
    a,b = precision*expit(eta_safe),precision*expit(-eta_safe)
    lx,l1 = np.log(z),np.log1p(-z)
    va,vb = lx-digamma(a)+digamma(precision),l1-digamma(b)+digamma(precision)
    return ((a-1)*lx+(b-1)*l1-betaln(a,b),
            (va-vb)*a*b/precision*(np.abs(eta)<20), a*va+b*vb)


def recover(y,h,train,test,c,mu,phi):
    """Solve the affine query equations for the stored global coefficients."""
    e,tau = int(c.E),int(c.tau)
    first = (e-1)*tau
    d = c.ma_coef
    rows = np.arange(first,len(y)-h)
    zz = logit(np.clip(design(y,rows,e,tau),1e-5,1-1e-5))
    tr,te = train-first,test-first
    all_x = np.c_[np.ones(len(rows)),(zz-zz[tr].mean(0))/np.maximum(zz[tr].std(0),.0001)]
    u = logit(y[rows])
    X = all_x.copy()
    C = np.zeros_like(u)
    for i in range(h,len(rows)):
        C[i] = d*(u[i]-C[i-h])
        X[i] -= d*X[i-h]
    beta = np.linalg.lstsq(X[te],logit(mu)-C[te],rcond=None)[0]
    eta = X@beta + C
    delta('affine_mu',expit(eta[te]),mu,1e-9)
    delta('global_phi',phi,phi[0],1e-9)
    _,s,t = beta_scores(y[train+h],eta[tr],np.log(phi[0]))
    eps = np.zeros_like(eta)
    eps[h:] = u[h:]-eta[:-h]
    grad = np.r_[s@X[tr],t.sum()] - 1e-6*np.r_[beta,np.log(phi[0])]
    if c.model.startswith('BM'):
        deriv = eps.copy()
        for i in range(h,len(rows)):
            deriv[i] -= d*deriv[i-h]
        grad = np.r_[grad,s@deriv[tr]-1e-6*d]
    delta('global_gradient_per_row',grad/len(tr),0.,.001)
    return all_x, tr, te, beta,d,np.log(phi[0]),eps


def monthly_check(folder,frame,y,raw,theta_logged):
    X,tr,te,b,d,lp,r = raw
    assert np.all(np.diff(tr)==1) and np.all(np.diff(te)==1) and tr[0]==0
    assert te[0]==tr[-1]+1
    global_coef = np.r_[b,d,lp]
    z = y[frame.day.iat[0]-len(tr):frame.day.iat[0]]
    assert len(z)==len(tr)
    logpast = np.r_[0.,logit(z[:-1])]
    xf = np.c_[X,r]
    n = len(tr)
    band = np.zeros((2,n))
    band[0] = 1.
    def frozen_fisher(weights_by_query):
        # Direct trigamma and the full score-information system, no series expansion.
        fits = np.tile(global_coef,(len(te),1))
        X0 = xf[tr]
        def iterate(p,w):
            eta = X0@p[:-1]
            _,s,t = beta_scores(z,eta,p[-1])
            g = np.r_[X0.T@(w*s),w@t]
            precision = np.exp(p[-1])
            a = precision*expit(eta)
            b = precision-a
            J = np.zeros((len(p),len(p)))
            for shape,sign in ((a,1.),(b,-1.)):
                dshape = np.c_[X0*(sign*a*b/precision)[:,None],shape]
                J += dshape.T@((w*polygamma(1,shape))[:,None]*dshape)
            J[-1,-1] -= w.sum()*precision**2*polygamma(1,precision)
            step = np.linalg.solve(J+np.eye(len(p))*1e-7,g)
            step /= max(1.,np.linalg.norm(step,ord=np.inf)/1.25)
            p += step
            p[:-1] = np.clip(p[:-1],-25.,25.)
            p[-1] = np.clip(p[-1],-2.,16.)
            return np.max(abs(step))
        for it in range(8):
            if max(iterate(p,w) for p,w in zip(fits,weights_by_query)) < 2.e-5:
                break
        out['fisher_iterations'] = it+1
        return fits
    def stats(p, rec):
        m = p[-2]
        if rec:
            band[1,:] = m
            eta = solve_banded((1,0),band,X[tr]@p[:-2]+m*logpast)
            resid = logpast - np.r_[0.,eta[:-1]]
            Z = solve_banded((1,0),band,np.c_[X[tr],resid])
        else:
            Z = xf[tr]
            eta = Z@p[:-1]
        ll,s,t = beta_scores(z,eta,p[-1])
        return ll,np.c_[s[:,None]*Z,t]
    for name,k in [('recursive.csv',theta_logged),('recursive_fixed.csv',1.)]:
        f = read(folder/name)
        assert np.allclose(f.theta,k,atol=1e-12) and list(f.date)==list(frame.date)
        delta('recursive_y',f.y,frame.y,1e-14)
        if name=='recursive.csv':
            delta('recursive_A',f.A,frame.BM_LOCAL,1e-14)
        assert (f.error<=f.bound+1e-10).all() and (f.bound>=0).all()
        for label in ['D','frozen']:
            assert f[label+'_ok'].eq(1).all()
            beta_check(f.y.to_numpy(),f[label+'_mu'].to_numpy(),f[label+'_phi'].to_numpy(),f[label].to_numpy())
        if k:
            distances = cdist(X[te],X[tr])
            ww = np.exp(-2*k*distances/distances.mean(1,keepdims=True))
            ww *= ww.sum(1,keepdims=True)/(ww**2).sum(1,keepdims=True)
            pars = frozen_fisher(ww)
            m = expit((xf[te]*pars[:,:-1]).sum(1))
            p = np.exp(pars[:,-1])
            losses = integral(f.y.to_numpy(),m,np.sqrt(m*(1-m)/(1+p)),(m*p,(1-m)*p))
            delta('fisher_A',losses,f.A,2.e-9)
        control = {'frozen':[], 'D':[]}
        for j in range(len(te)):
            i = te[j]
            dist = np.linalg.norm(X[tr]-X[i],axis=1)
            w = np.exp(-2*k*dist/dist.mean())
            w /= (w@w)/w.sum()
            for rec,label in [(True,'D'),(False,'frozen')]:
                def objective(p):
                    loglike,grad = stats(p,rec)
                    return -w@loglike+5e-7*(p@p),-w@grad+1e-6*p
                res = minimize(objective,global_coef,method='L-BFGS-B',jac=True,
                               bounds=[(-25.,25.)]*len(b)+[(-.95,.95),(-2.,16.)],
                               options={'maxiter':3000,'maxcor':50,'ftol':1e-12,'maxls':50})
                assert res.success
                p = res.x
                if rec:
                    q = 0.
                    for ii in range(i):
                        future_z = y[frame.day.iat[0]-len(tr)+ii]
                        q = logit(future_z)-X[ii]@p[:-2]-p[-2]*q
                    pred = expit(X[i]@p[:-2]+p[-2]*q)
                    error = abs(p[-2]*(q-r[i]))
                    bound = (abs(p[-2])/(1-abs(p[-2]))*np.max(np.linalg.norm(xf[:i+1],axis=1))
                             *np.linalg.norm(p[:-1]-global_coef[:-1]))
                    assert error <= bound+1e-9
                    delta('recursive_error',error,f.error.iloc[j],1e-4)
                else:
                    pred = expit(xf[i]@p[:-1])
                delta('refit_mu',pred,f[label+'_mu'].iloc[j],1e-4)
                delta('refit_d',p[-2],f[label+'_d'].iloc[j],2e-3)
                delta('refit_logphi',p[-1],np.log(f[label+'_phi'].iloc[j]),1e-3)
                eta_new = np.array([pred])
                variance = eta_new*(1.-eta_new)/(1.+np.exp(p[-1]))
                au,bu = eta_new*np.exp(p[-1]),(1-eta_new)*np.exp(p[-1])
                new_loss = integral(np.array([f.y.iloc[j]]),eta_new,np.sqrt(variance),(au,bu))[0]
                delta('refit_crps',new_loss,f[label].iloc[j],1e-4)
                control[label].append(new_loss)
                out['refits'] = out.get('refits',0)+1
        fmean,dmean = np.mean(control['frozen']),np.mean(control['D'])
        print('monthly',name,'means A, frozen, D',f.A.mean(),f.frozen.mean(),f.D.mean(),
              'independent frozen, D',fmean,dmean,flush=True)
        assert np.sign(fmean-dmean)==np.sign(f.frozen.mean()-f.D.mean())


def check():
    tests,choices = read(V/'test.csv'),read(V/'choices.csv')
    assert tests[['h','date']].drop_duplicates().shape[0]==len(tests)
    count = screens = vals = 0
    for h in (1,7,30,60):
        folder = V/('monthly_1' if h==1 else f'daily_{h}')
        dates,y = data(h==1)
        original = splits(dates,h)
        finalists,n = screening(folder,h,y,original)
        screens += n
        span = max((e-1)*tau for e,tau in finalists)
        rows = [s[s>=span] for s in original]
        tr,va,lib,te = rows
        assert tr[-1]+h<=va[0] and va[-1]+h<=te[0] and lib[-1]+h<=te[0]
        t = read(folder/'test.csv')
        c = read(folder/'choices.csv')
        v = read(folder/'validation.csv')
        pd.testing.assert_frame_equal(t,tests.loc[tests.h==h].reset_index(drop=True),check_dtype=False)
        pd.testing.assert_frame_equal(c,choices.loc[choices.h==h].reset_index(drop=True),check_dtype=False)
        assert np.array_equal(t.day,te+1)
        assert list(t.date)==list(dates[te+h].strftime('%Y-%m-%d'))
        assert list(t.issue)==list(dates[te].strftime('%Y-%m-%d'))
        delta('observations',t.y,y[te+h],1e-14)
        delta('persistence',t.persistence,abs(y[te+h]-y[te]),1e-14)
        assert (v.opt_ok & ~v.fallback).all() and np.isfinite(v.CRPS).all()
        assert (c.validopt.eq(1)&c.testopt.eq(1)&c.fallback.eq(0)).all()
        assert set(zip(v.E,v.tau))==set(finalists)
        vals += len(v)
        theta,cs,ls = benchmark(y,h,rows,finalists[0])
        assert t.smap_theta.eq(theta).all()
        delta('classical',cs,t.classical,3e-7)
        delta('linear',ls,t.linear,3e-7)
        assert len(c)==10 and c.model.nunique()==10
        archive = np.load(folder/'forecast.npz')
        for row in c.itertuples(index=False):
            key = row.model
            family,scope = key.split('_')
            subset = v.loc[v.family==family]
            if scope!='ANCHOR':
                subset = subset.loc[subset.lam==0]
            if scope in ('TIME','GLOBAL'):
                subset = subset.loc[subset.theta==0]
            if scope in ('LOCAL','GLOBAL'):
                subset = subset.loc[subset.H==0]
            names = ['CRPS','E','tau','theta','H','lam']
            winner = subset.sort_values(names).iloc[0]
            delta('chosen',winner[names].to_numpy(dtype=float),
                  [row.val,row.E,row.tau,row.theta,row.H,row.lam],1e-12)
            mu,phi,m,short,atom = [archive[key+'_'+p] for p in ('mu','phi','m','short','p')]
            assert (atom==0).all()
            beta_check(t.y.to_numpy(),mu,phi,t[key].to_numpy())
            count += len(te)
            x,q = [logit(design(y,b,row.E,row.tau)) for b in (lib,te)]
            dist = cdist(q/x.std(0),x/x.std(0))
            lw = -2*row.theta*dist/dist.mean(1)[:,None]
            if row.H:
                lw -= np.log(2)*(te[:,None]-lib)/row.H
            weights = np.exp(lw-lw.max(1,keepdims=True))
            mass = 1/np.square(weights/weights.sum(1,keepdims=True)).sum(1)
            delta('Kish',mass,m,1e-9)
            delta('median_m',np.median(mass),row.m,1e-9)
            assert np.array_equal(short,mass<row.E+3+int(family=='BM'))
            assert row.short==short.sum()
            if scope=='GLOBAL':
                raw = recover(y,h,lib,te,row,mu,phi)
                if h==1 and family=='BM':
                    monthly_check(folder,t,y,raw,c.loc[c.model=='BM_LOCAL','theta'].iat[0])
        print(h,'rows',list(map(len,rows)),'screen',n,'validation',len(v),
              'test dates',t.date.iloc[0],t.date.iloc[-1],flush=True)
    assert count == 10*len(tests)
    print('screens',screens,'val candidates',vals,'chosen',len(choices),
          'origins',len(tests),'beta scores',count,'recursive+frozen scores',4*len(tests.loc[tests.h==1]))
    for k,v in sorted(out.items()):
        print(k, '%.10g'%v)


if __name__ == '__main__':
    check()

