from pathlib import Path
import numpy as np,pandas as pd,subprocess,zipfile,hashlib,json
url='https://github.com/Nixtla/m5-forecasts/raw/main/datasets/m5.zip'
subprocess.run(['curl','-fsSL','--retry','3','-o','m5.zip',url],check=True)
z=zipfile.ZipFile('m5.zip')
files={Path(k).name:k for k in z.namelist() if k.endswith('.csv') and not k.startswith('__MACOSX')}
print(list(files),flush=True)
def read(k):return pd.read_csv(z.open(files[k]))
cal=read('calendar.csv')
price=read('sell_prices.csv')
print(cal.columns,cal.head(1),price.columns,flush=True)
cal=cal.sort_values('date').reset_index(drop=True)
assert str(cal.date.iloc[0])[:10]=='2011-01-29'
cal['d']=['d_'+str(i+1) for i in range(len(cal))]
key=['store_id','item_id']
assert not price.duplicated(key+['wm_yr_wk']).any() and not cal.d.duplicated().any()
train=read(next(k for k in files if 'sales_train_evaluation' in k) if 'sales_train_evaluation.csv' in files else next(k for k in files if 'sales_train' in k))
print(train.columns,train.shape,flush=True)
assert len(train)==30490 and not train.duplicated(key).any()
train=train.set_index(key)
for k in files:
    if k=='sales_test_evaluation.csv':
        test=read(k)
        if set(key)<=set(test):
            extra=[i for i in test if i.startswith('d_') and i not in train]
            if extra:train=train.join(test.set_index(key)[extra],validate='1:1')
days=[i for i in train if i.startswith('d_')]
assert days==['d_'+str(i+1) for i in range(len(days))] and len(days)>=1913
cal=cal.set_index('d').loc[days]
dates=pd.to_datetime(cal.date)
assert (dates.diff().dropna().dt.days==1).all()
y=train[days].to_numpy(dtype=np.float32)
assert np.isfinite(y).all() and (y>=0).all()
Path('data').mkdir(exist_ok=True)
groups=train.reset_index().groupby(['store_id','cat_id']).indices
assert len(groups)==30
daily=pd.DataFrame({s+'_'+c:y[ix].sum(axis=0).astype(int) for (s,c),ix in groups.items()},index=dates)
assert daily.sum().sum()==int(y.sum(dtype=float))
for year,part in daily.groupby(dates.dt.year.to_numpy()):part.to_csv(f'data/{year}.csv')
# Compare whole consecutive weeks of identical items with and without a price cut.
weeks=cal.wm_yr_wk.unique()
p=price.pivot(index=key,columns='wm_yr_wk',values='sell_price').reindex(index=train.index,columns=weeks).to_numpy()
gross=missing=0
totals=np.zeros((2,3))
for j,w in enumerate(weeks):
    ix=np.flatnonzero(cal.wm_yr_wk.to_numpy()==w)
    units=y[:,ix].sum(axis=1)
    gross+=float(np.nansum(units*p[:,j]))
    missing+=int(units[~np.isfinite(p[:,j])].sum())
    if j and len(ix)==prevlen==7:
        for i,mask in enumerate([p[:,j]<p[:,j-1],p[:,j]==p[:,j-1]]):
            totals[i]+=[mask.sum(),prev[mask].sum(),units[mask].sum()]
    prev,prevlen=units,len(ix)
q=dict(source=url,sha256=hashlib.sha256(Path('m5.zip').read_bytes()).hexdigest(),days=len(days),rows=len(train),skus=train.reset_index().item_id.nunique(),zeros=int((y==0).sum()),price_rows=len(price),units=int(daily.sum().sum()),gross=round(gross,2),missing=missing,comparison=totals.astype(int).tolist(),start=str(dates.iloc[0].date()),end=str(dates.iloc[-1].date()))
print(q)
Path('data/audit.json').write_text(json.dumps(q,indent=2))
