"""Thực nghiệm RQ1-RQ2 trên dữ liệu MÔ PHỎNG. Chạy: python thuc_nghiem.py
Mọi giả định sinh dữ liệu nằm trong GIA_DINH; kết quả chỉ áp dụng cho các kịch bản này."""
import json, numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
MARKS=[10,15,20,25]; NH=200; NM=24; SEED=20261116
GIA_DINH=dict(so_ho=NH,so_thang=NM,chi_co_so_trung_binh=9.0e6,do_lech_co_so=0.4,
 tet_thang_1_2=1.20,thang_12=1.08,xu_huong_thang=0.005,nhieu_thang_sigma=[0.08,0.12,0.18],nhieu_ngay_sigma=0.45,
 bien_han_muc=[0.0,0.14],xs_dot_bien_don=0.06,xs_chuoi_chi_cao=0.06,chia='train T4-T16, val T17-T20, test T21-T24 (theo thời gian)')
def sim(seed,sig):
    r=np.random.default_rng(seed); base=r.lognormal(np.log(9e6),0.4,NH); a=r.uniform(0,1.2,NH); mg=r.uniform(0,0.14,NH)
    rows=[]; d=np.arange(1,31); wk=np.where((d%7)>=5,1.2,1.0)
    for h in range(NH):
        prev=[]
        for m in range(NM):
            moy=m%12; se=1.20 if moy in(0,1) else 1.08 if moy==11 else 1.0
            mean=base[h]*se*(1+0.005*m); T=mean*np.exp(r.normal(0,sig)-sig**2/2)
            w=(1+a[h]*np.exp(-d/6))*wk; x=T*w/w.sum()*np.exp(r.normal(0,0.45,30)-0.45**2/2)
            sp=ch=0
            if r.random()<0.06: sp=1; x[r.integers(4,30)]+=T*r.uniform(0.15,0.35)
            if r.random()<0.06: ch=1; s=r.integers(4,25); x[s:s+r.integers(3,6)]*=r.uniform(1.8,2.5)
            c=np.cumsum(x); L=mean*(1+mg[h]); tot=c[-1]; cross=int(np.argmax(c>L))+1 if tot>L else 0
            rows.append(dict(ho=h,thang=m,L=L,total=tot,cross=cross,spike=sp,streak=ch,prev=prev[-1] if prev else np.nan,
              avg3=np.mean(prev[-3:]) if len(prev)>=3 else np.nan,**{f'c{k}':c[k-1] for k in range(1,31)},moy=moy))
            prev.append(tot)
    return pd.DataFrame(rows).query('thang>=3').reset_index(drop=True)
def long(df):
    out=[]
    for d in MARKS:
        t=df[['ho','thang','L','total','cross','prev','avg3','moy']].copy(); t['d']=d; t['cum']=df[f'c{d}']; t['last5']=(df[f'c{d}']-df[f'c{d-5}'])/5*30; out.append(t)
    return pd.concat(out,ignore_index=True)
def feats(t): return np.c_[t.d,t.cum/t.d*30/t.L,t.prev/t.L,t.avg3/t.L,t.last5/t.L,t.cum/t.L,t.moy]
def feats2(t): return np.c_[t.d,t.cum/t.d*30/t.avg3,t.prev/t.avg3,t.last5/t.avg3,t.cum/t.avg3,t.moy]
def wape(f,y): return np.abs(f-y).sum()/y.sum()
def run(seed,sig):
    df=sim(seed,sig); T=long(df); tr,va,te=[T[T.thang.between(a,b)].copy() for a,b in((3,15),(16,19),(20,23))]
    s={d:np.median((tr[tr.d==d].cum/tr[tr.d==d].total)) for d in MARKS}
    for t in(tr,va,te):
        t['lin']=t.cum/t.d*30; t['ratio']=t.cum/t.d.map(s); t['prev_m']=t.prev; t['avg3_m']=t.avg3
    best=None
    for ne in(100,300):
        for md in(2,3):
            g=GradientBoostingRegressor(n_estimators=ne,max_depth=md,learning_rate=0.05,subsample=0.8,random_state=seed).fit(feats(tr),tr.total/tr.L)
            w=wape(g.predict(feats(va))*va.L,va.total)
            if best is None or w<best[0]: best=(w,g,(ne,md))
    g=best[1]
    b2=None
    for ne in(100,300):
        for md in(2,3):
            g2=GradientBoostingRegressor(n_estimators=ne,max_depth=md,learning_rate=0.05,subsample=0.8,random_state=seed).fit(feats2(tr),tr.total/tr.avg3)
            w=wape(g2.predict(feats2(va))*va.avg3,va.total)
            if b2 is None or w<b2[0]: b2=(w,g2)
    for t in(tr,va,te): t['ml']=g.predict(feats(t))*t.L; t['ml_nl']=b2[1].predict(feats2(t))*t.avg3
    return df,tr,va,te,best[2]
M=['lin','ratio','prev_m','avg3_m','ml','ml_nl']
def alerts(t,meth,th):
    t=t.assign(trig=t[meth]>=th*t.L).sort_values(['ho','thang','d']); g=t[t.trig].groupby(['ho','thang']).d.min()
    k=t.groupby(['ho','thang']).agg(cross=('cross','first')).join(g.rename('a')); return k
def score(k,kk):
    ov=k.cross>0; has=k.a.notna(); tp=ov&has&(k.a<k.cross); fn=ov&~tp; fp=~ov&has
    n=len(k); return dict(cost=(fp.sum()+kk*fn.sum())/n,recall=tp.sum()/max(ov.sum(),1),far=fp.sum()/max((~ov).sum(),1),
      lead=float((k.cross-k.a)[tp].mean()) if tp.any() else float('nan'),n=n,n_ov=int(ov.sum()),fp=int(fp.sum()),fn=int(fn.sum()),tp=int(tp.sum()))
def rq2(va,te):
    res={}; grid=np.arange(0.80,1.21,0.02)
    for kk in(2,3,5):
        for m in M:
            th=min(grid,key=lambda x:score(alerts(va,m,x),kk)['cost']); res[f'{m}|{kk}']=dict(theta=round(float(th),2),**score(alerts(te,m,th),kk))
        k0=alerts(te,'lin',9); res[f'never|{kk}']=score(k0,kk); res[f'always|{kk}']=score(alerts(te,'lin',0),kk)
    return res
import sys
def do_nhay():
    out={}
    # độ nhạy: 3 mức nhiễu x 5 seed
    sens=[]
    for sig in(0.08,0.12,0.18):
        for sd in range(5):
            _,_,v,t,_=run(100+sd,sig); rr=rq2(v,t)
            sens.append(dict(sigma=sig,seed=100+sd,wape20={m:float(wape(t[t.d==20][m],t[t.d==20].total)) for m in M},
              cost3={m:rr[f'{m}|3']['cost'] for m in M+['never','always']}))
    json.dump(sens,open('ket_qua_do_nhay.json','w'),ensure_ascii=False,indent=1)

if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='nhay': do_nhay()
elif __name__=='__main__':
    out={'gia_dinh':GIA_DINH}; df,tr,va,te,cfg=run(SEED,0.12)
    out['chinh']=dict(seed=SEED,sigma=0.12,cau_hinh_ml=cfg,n_ky_test=int(te.groupby(['ho','thang']).ngroups),ti_le_vuot_test=float((te.drop_duplicates(['ho','thang']).cross>0).mean()),
      ngay_vuot_trung_vi=float(te.drop_duplicates(['ho','thang']).query('cross>0').cross.median()),
      wape={str(d):{m:float(wape(te[te.d==d][m],te[te.d==d].total)) for m in M} for d in MARKS},
      mae={str(d):{m:float(np.abs(te[te.d==d][m]-te[te.d==d].total).mean()) for m in M} for d in MARKS})
    # bootstrap theo hộ: WAPE(ml) - WAPE(ratio) ở từng mốc
    r=np.random.default_rng(1); hos=te.ho.unique(); bs={}
    for mm in('ml','ml_nl'):
      for d in MARKS:
        x=te[te.d==d]; grp={h:x[x.ho==h] for h in hos}; dl=[]
        for _ in range(300):
            s=pd.concat([grp[h] for h in r.choice(hos,len(hos))]); dl.append(wape(s[mm],s.total)-wape(s.ratio,s.total))
        bs[mm+'|'+str(d)]=[float(np.percentile(dl,2.5)),float(np.percentile(dl,97.5))]
    out['chinh']['bootstrap_ml_tru_ratio']=bs; out['rq2']=rq2(va,te)
    json.dump(out,open('ket_qua.json','w'),ensure_ascii=False,indent=1)
    df.drop(columns=[f'c{k}' for k in range(1,31) if k not in MARKS+[30]]).to_csv('du_lieu_mo_phong.csv',index=False)
    print('xong')
