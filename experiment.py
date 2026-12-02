"""Synthetic randomized-trial study of capacity-constrained policy learning.
Not a policy for actual people. Run: python experiment.py
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path(__file__).parent / 'results'
FEATURES = ['group', 'qualification', 'unemployment_months', 'prior_experience', 'access_barrier']

def population(n, rng, scenario='base'):
    g = rng.binomial(1, .40, n)
    q = rng.normal(.2 - .35*g, .9, n)
    m = np.clip(rng.gamma(2.2, 4, n) + 3*g, 0, 36)
    e = rng.normal(.15-.15*g, 1, n)
    barrier = rng.binomial(1, expit(-1.1 + 1.2*g), n)
    p0 = expit(.10 + .75*q + .5*e - .075*m - .9*barrier - .35*g)
    # Deliberately heterogeneous effects: longer unemployment increases potential
    # benefit up to a point; access barriers reduce the effect of this intervention.
    logit_gain = .25 + 1.15*np.exp(-((m-10)/8)**2) + .30*q - .85*barrier
    if scenario == 'accessible_program':
        logit_gain += .85*barrier + .45*g
    p1 = expit(np.log(p0/(1-p0)) + logit_gain)
    a = rng.binomial(1, .5, n)
    y = rng.binomial(1, np.where(a==1,p1,p0))
    return pd.DataFrame(dict(group=g,qualification=q,unemployment_months=m,prior_experience=e,access_barrier=barrier,treatment=a,outcome=y,p0=p0,p1=p1,tau=p1-p0))

def fit_trial(train, test, seed):
    # Treatment-specific outcome models; random treatment provides identification
    # under the specified synthetic trial assumptions. No oracle columns in X.
    preds=[]
    for a in [0,1]:
        d=train[train.treatment==a]
        model=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=2,random_state=seed)
        model.fit(d[FEATURES],d.outcome)
        preds.append(model.predict_proba(test[FEATURES])[:,1])
    return preds[0],preds[1]-preds[0]

def top(score,k):
    return np.argsort(-np.asarray(score),kind='stable')[:k]

def constrained(score, group, k, tolerance):
    """Exact best additive-score allocation under absolute selection-rate gap.
    Enumerate feasible counts in group 1; prefix sums give optimum within group.
    """
    score=np.asarray(score); group=np.asarray(group)
    a=np.flatnonzero(group==0); b=np.flatnonzero(group==1)
    a=a[top(score[a],len(a))]; b=b[top(score[b],len(b))]
    pa=np.r_[0,np.cumsum(score[a])]; pb=np.r_[0,np.cumsum(score[b])]
    feasible=[]
    for j in range(max(0,k-len(a)), min(k,len(b))+1):
        gap=abs((k-j)/len(a)-j/len(b))
        if gap<=tolerance+1e-12: feasible.append((pa[k-j]+pb[j],j))
    if not feasible: raise ValueError('No feasible group counts for this tolerance')
    _,j=max(feasible)
    return np.r_[a[:k-j],b[:j]]

def make_survey(seed=41,n=1200):
    """Simulated paired choices. Not observed public preferences.
    Profiles independently randomized; utility slopes per 10 percentage points.
    """
    rng=np.random.default_rng(seed)
    x=rng.choice([.2,.4,.6,.8],(n,2)) # risk of remaining unemployed without support
    b=rng.choice([.05,.10,.15,.20],(n,2)) # incremental probability of employment
    # All combinations feasible because incremental benefit <= baseline unemployment risk.
    dx=(x[:,0]-x[:,1])/.1; db=(b[:,0]-b[:,1])/.1
    p=expit(.30*dx+.80*db)
    chosen=rng.binomial(1,p)
    d=pd.DataFrame(dict(task_id=np.arange(n),left_need=x[:,0],right_need=x[:,1],left_benefit=b[:,0],right_benefit=b[:,1],chosen_left=chosen,synthetic=True))
    fit=LogisticRegression(C=1e6,fit_intercept=True).fit(np.c_[dx,db],chosen)
    return d,fit.coef_[0],float(fit.intercept_[0])

def evaluate(df,idx,policy,seed,scenario):
    select=np.zeros(len(df),bool); select[idx]=True
    assert len(np.unique(idx))==len(idx)
    g=df.group.to_numpy(); tau=df.tau.to_numpy(); p0=df.p0.to_numpy()
    r=[select[g==i].mean() for i in [0,1]]
    return dict(seed=seed,scenario=scenario,policy=policy,allocated=int(select.sum()),gain_per_1000=1000*np.sum(tau[select])/len(df),employment_rate=(p0+select*tau).mean(),allocation_rate_A=r[0],allocation_rate_B=r[1],gap_pp=100*abs(r[0]-r[1]),signed_gap_pp=100*(r[1]-r[0]),mean_need_selected=(1-p0[select]).mean(),gain_A_per_1000=1000*np.mean((select*tau)[g==0]),gain_B_per_1000=1000*np.mean((select*tau)[g==1]))

def run(n_seeds=12):
    OUT.mkdir(exist_ok=True)
    survey,coef,intercept=make_survey()
    survey.to_csv(OUT/'simulated_choices.csv',index=False)
    pd.DataFrame({'attribute':['need','benefit','left_position'], 'true_coefficient':[.30,.80,0], 'estimated_coefficient':[coef[0],coef[1],intercept]}).to_csv(OUT/'choice_coefficients.csv',index=False)
    weight=coef[0]/coef[1]
    rows=[]; frontier=[]; diagnostics=[]
    for scenario in ['base','accessible_program']:
        for seed in range(n_seeds):
            rng=np.random.default_rng(2026+seed)
            train=population(6000,rng,scenario); test=population(2000,rng,scenario)
            p0,tau=fit_trial(train,test,seed); g=test.group.to_numpy(); k=len(test)//5
            scores={'Random':rng.random(len(test)), 'Need-first':1-p0,'Benefit-first':tau,'Preference-weighted':tau+weight*(1-p0),'Oracle benefit':test.tau.to_numpy()}
            policies={p:top(score,k) for p,score in scores.items()}
            policies['Benefit + parity']=constrained(tau,g,k,.005)
            policies['Preference + parity']=constrained(scores['Preference-weighted'],g,k,.005)
            for name,ids in policies.items():
                assert len(ids)==k
                rows.append(evaluate(test,ids,name,seed,scenario))
            for tol in [.005,.025,.05,.10,.15,.20,.30,.50,1.0]:
                ids=constrained(tau,g,k,tol)
                r=evaluate(test,ids,'constrained benefit',seed,scenario); r['tolerance_pp']=100*tol; frontier.append(r)
            diagnostics.append(dict(scenario=scenario,seed=seed,tau_rmse=float(np.sqrt(np.mean((tau-test.tau)**2))),tau_correlation=float(np.corrcoef(tau,test.tau)[0,1]),baseline_rmse=float(np.sqrt(np.mean((p0-test.p0)**2)))))
    d=pd.DataFrame(rows); d.to_csv(OUT/'policy_runs.csv',index=False)
    cols=['gain_per_1000','gap_pp','mean_need_selected','allocation_rate_A','allocation_rate_B','gain_A_per_1000','gain_B_per_1000']
    summary=d.groupby(['scenario','policy'])[cols].agg(['mean','std']); summary.columns=['_'.join(c) for c in summary.columns]; summary.reset_index().to_csv(OUT/'summary.csv',index=False)
    fr=pd.DataFrame(frontier); fr.to_csv(OUT/'fairness_frontier.csv',index=False)
    pd.DataFrame(diagnostics).to_csv(OUT/'estimation_diagnostics.csv',index=False)
    # Seed-level paired comparisons rather than unpaired standard errors.
    piv=d.pivot(index=['scenario','seed'],columns='policy',values='gain_per_1000')
    contrasts=pd.DataFrame({'benefit_minus_need':piv['Benefit-first']-piv['Need-first'],'parity_cost':piv['Benefit-first']-piv['Benefit + parity'],'oracle_regret':piv['Oracle benefit']-piv['Benefit-first']})
    contrasts.reset_index().to_csv(OUT/'paired_contrasts.csv',index=False)
    order=['Random','Need-first','Benefit-first','Benefit + parity','Preference-weighted','Preference + parity','Oracle benefit']
    fig,ax=plt.subplots(figsize=(10,5.3))
    base=d[d.scenario=='base'].groupby('policy').gain_per_1000.agg(['mean','std']).loc[order]
    ax.barh(order,base['mean'],xerr=base['std'],color=['#94a3b8','#94a3b8','#2563eb','#0f766e','#a16207','#0f766e','#64748b'],capsize=3)
    ax.invert_yaxis(); ax.set_xlabel('Expected additional employment outcomes per 1,000 (synthetic)'); ax.set_title('Equal budget, different allocation objectives',loc='left',fontweight='bold'); ax.spines[['top','right']].set_visible(False); ax.grid(axis='x',alpha=.2); fig.tight_layout(); fig.savefig(OUT/'policy_value.png',dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5))
    for scenario,label in [('base','Base scenario'),('accessible_program','More accessible program')]:
        agg=fr[fr.scenario==scenario].groupby('tolerance_pp')[['gain_per_1000','gap_pp']].mean(); ax.plot(agg.gap_pp,agg.gain_per_1000,'o-',label=label)
    ax.set_xlabel('Realized absolute allocation-rate gap (percentage points)'); ax.set_ylabel('Expected additional outcomes per 1,000'); ax.set_title('Fairness–utility trade-off under estimated benefits',loc='left',fontweight='bold'); ax.legend(); ax.grid(alpha=.2); ax.spines[['top','right']].set_visible(False); fig.tight_layout(); fig.savefig(OUT/'frontier.png',dpi=180); plt.close(fig)
    print(summary[['gain_per_1000_mean','gap_pp_mean','mean_need_selected_mean']].round(3).to_string()); print('Simulated choice weights:',coef,'ratio',weight)
    return d

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seeds',type=int,default=12); args=p.parse_args(); run(args.seeds)
