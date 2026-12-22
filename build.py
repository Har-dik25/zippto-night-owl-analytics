"""Run from the repository root with the original v1.1 files in data/."""
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from scipy import stats

out = Path('results')
out.mkdir(exist_ok=True)
db = duckdb.connect()
db.execute(Path('clean.sql').read_text())
def df(sql):
    return db.execute(sql).df()

def save(name, frame):
    frame.to_csv(out/f'{name}.csv', index=False)
    print(frame.to_string(index=False))

checks = {
 'raw': 'select count(*) from raw',
 'raw UTC': "select count(*) from raw where ends_with(created_at,'Z')",
 'unique IDs': 'select count(*) from dedup',
 'unique normalized events': 'select count(*) from (select distinct * exclude(city,source_system,created_at) from raw)',
 'UTC flag mismatch': "select count(*) from raw where (source_system='legacy_pos')!=ends_with(created_at,'Z')",
 'raw city repairs': 'select count(*) from raw r join stores s using(store_id) where r.city!=s.city',
 'raw band changes': 'select count(*) from raw where (hour(ist)<4)!=(hour(created_at::timestamp)<4)',
 'launch changes': "select count(*) from raw where (ist::date>='2026-09-28')!=(created_at::timestamp::date>='2026-09-28')",
 'raw tests':'select count(*) from raw where is_test',
 'valid':'select count(*) from valid',
 'cancelled':"select count(*) from valid where status='CANCELLED'",
 'refunds':'select count(*) from refunds',
 'linked':'select count(*) from delivered where refund>0 and refund<=gmv',
 'bad facts':"""select count(*) from delivered d left join users u using(customer_id)
 left join 'data/riders.csv' r on d.rider_id=r.rider_id
 where timely is null or d.city!=u.city or r.city!=d.city or r.rider_id is null or revenue is null or rider is null""",
 'delivered':'select count(*) from delivered',
 'users':'select count(distinct customer_id) from panel where freq is not null',
 'assignments':"select count(*) from 'data/experiment_assignment.csv' where assigned_at='2026-09-28'",
 'nights':'select count(*) from nights',
 'idle':'select count(*) from nights where n=0',
 'night orders':'select sum(freq) from panel',
 'allocated':'select round(sum(store_cost),2) from post',
 'fee exceptions':"""select count(*) from post where band='Night' and delivery_fee!=if(experiment_group='control',25,0)""",
}
audit = {k:db.execute(q).fetchone()[0] for k,q in checks.items()}
save('audit',pd.DataFrame(audit.items(),columns=['check','rows_or_inr']))
assert db.execute('select count(*) from (select distinct * from raw)').fetchone()[0]==339116
assert db.execute('select count(*) from panel where pre+freq+daytime=0').fetchone()[0]==1666
assert list(audit.values())==[340249,102224,336547,336547,0,102359,17710,201,917,335647,8661,10005,10005,0,316981,42000,42000,896,0,29343,2060800,0]
assert db.execute("select count(*),sum(freq),sum(daytime) from panel").fetchone()==(42000,29343,144383)
assert db.execute("select count(*) from (select store_id,dt from post where band='Night' group by all having abs(sum(store_cost)-2300)>0.001)").fetchone()[0]==0
answers=['# Answers | Zippto v1.1','', 'Run clean.sql first in DuckDB. Amounts in INR.','','|Question|Answer|SQL|','|---|---|---|']
for block in Path('answers.sql').read_text().strip().split(';'):
    if not block.strip(): continue
    title,q = block.strip()[3:].split('\n',1)
    result=db.execute(q).fetchall()
    print(title,result)
    ans='<br>'.join(' · '.join(map(str,row)) for row in result)
    answers.append(f'|{title}|{ans}|<code>{q.replace(chr(10)," ").replace("<","&lt;")}</code>|')
(out/'answers.md').write_text('\n'.join(answers),encoding='utf8')

for key in ['city','hr','store_id','experiment_group']:
    save(key,df(f"""select {key},band,sum(orders) as n,sum(gmv)/sum(orders) aov,
    avg(discount) discount,avg(delivery_fee) fee,sum(revenue)/sum(orders) revenue,
    sum(rider)/sum(orders) rider,sum(pack)/sum(orders) pack,sum(store_cost)/sum(orders) fixed,
    sum(cm)/sum(orders) margin,sum(cm) total_cm,sum(cm-.22*refund)/sum(orders) after_refund
    from post group by all order by 1,2""") if key in ['city','experiment_group'] else
    df(f"""select {key},city,band,sum(orders) as n,avg(gmv) aov,avg(discount) discount,avg(delivery_fee) fee,
    sum(revenue)/sum(orders) revenue,sum(rider)/sum(orders) rider,sum(pack)/sum(orders) pack,
    sum(store_cost)/sum(orders) fixed,sum(cm)/sum(orders) margin,sum(cm) total_cm
    from post group by all order by 1,2,3"""))

p=df("""select panel.*,w.* exclude(customer_id) from panel left join (pivot
 (select customer_id,wk from post where band='Night') on wk in (1,2,3,4,5,6,7,8)
 using count(*)) w using(customer_id)""").fillna(0)
f=p.experiment_group.eq('free_delivery')
print('SRM',stats.binomtest(f.sum(),len(p)).pvalue,'city',stats.chi2_contingency(pd.crosstab(p.city,f)).pvalue)
print(pd.crosstab(p.city,f))
print(p.groupby(p.freq>0)[['pre','daytime','freq']].agg(['mean','size','sum']))
# Ratio metrics use one influence value per assigned customer, including nonbuyers.
rows=[]
def contrast(label,x,den=None):
    estimates=[]
    for mask in (f,~f):
        y=np.asarray(x[mask],float)
        z=np.ones_like(y) if den is None else np.asarray(den[mask],float)
        m=y.sum()/z.sum()
        estimates.append((m,((y-m*z)/z.mean()).var(ddof=1)/len(y)))
    (a,va),(b,vb)=estimates
    diff=a-b
    se=np.sqrt(va+vb)
    rows.append([label,a,b,diff,diff-1.96*se,diff+1.96*se,2*stats.norm.sf(abs(diff/se))])
    if label=='Frequency':
        err=1.96*np.sqrt(va/a**2+vb/b**2)
        print('relative 95%',100*(a/b*np.exp(np.array([-err,err]))-1))
contrast('Pre orders',p.pre)
contrast('Pre GMV',p.pre_gmv)
contrast('Conversion pp',100*(p.freq>0))
contrast('Frequency',p.freq)
contrast('Repeat pp',100*(p.freq>=2))
contrast('Orders per buyer',p.freq,p.freq>0)
contrast('AOV',p.basket,p.freq)
contrast('Variable per order',p.variable,p.freq)
contrast('Variable per user',p.variable)
# Common fixed capacity, split equally per assignee for causal comparisons.
fixed_per_user = db.execute("select sum(fixed) from nights").fetchone()[0] / len(p)
contrast('Night CM per user',p.variable-fixed_per_user)
contrast('All CM per user',p.total-fixed_per_user)
contrast('Day orders',p.daytime)
contrast('Day change',p.daytime-p.pre)
for i in range(1,9):
    contrast('Week '+str(i),p[str(i)])
contrast('Late minus early',(p['7']+p['8']-p['1']-p['2'])/2)
save('experiment',pd.DataFrame(rows,columns=['metric','free','control','difference','low','high','p']))
weekly=df("select wk,sum(orders) n from post where band='Night' group by wk order by wk")
y=weekly.n.to_numpy()
print('weekly',y)
for k in [1,2,4]:
    print(k,'rolling MAE',np.mean([abs(y[i]-y[i-k:i].mean()) for i in range(4,8)]))
save('forecast',pd.DataFrame({'week_start':pd.date_range('2026-11-23',periods=4,freq='7D'),
    'current_mix':y[-4:].mean(),'low_scenario':min(y[-4:]),'high_scenario':max(y[-4:])}))
db.execute("""copy (select city,store_id,experiment_group,wk,band,hr,
 dense_rank() over(order by hash(customer_id),customer_id) buyer,
 orders,gmv::double gmv,cm,timely,refund::double refund,
 discount::double discount,delivery_fee::double fee,revenue,rider,pack,store_cost
 from post)
 to 'results/dashboard.parquet' (format parquet,compression zstd)""")

