import argparse,csv,json,platform,statistics,time
from pathlib import Path
from joins import *

def load(root,folder,k,n):
    rs=[]
    for i in range(1,k+1):
        p=root/folder/f'R{i}.txt'
        rows=[tuple(map(int,l.split())) for l in p.read_text().splitlines() if l.strip()]
        if len(rows)!=n or any(len(r)!=2 for r in rows): raise ValueError(f'Invalid relation {p}: {len(rows)} rows')
        rs.append(set(rows))
    return rs

def bench(fn,rs,repeats):
    times=[]; result=None
    for _ in range(repeats):
        result=None
        t=time.perf_counter(); result=fn(rs); times.append((time.perf_counter()-t)*1000)
    return result,{'rows':len(result),'median_ms':statistics.median(times),'samples_ms':times}

def save(p,rows):
    with p.open('w',newline='') as f: csv.writer(f,delimiter=' ').writerows(sorted(rows))

def main():
    p=argparse.ArgumentParser(); p.add_argument('data',type=Path); p.add_argument('--out',type=Path,default=Path('results')); p.add_argument('--repeats',type=int,default=5); a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    report={'platform':platform.platform(),'python':platform.python_version(),'repeats':a.repeats,'timing':'algorithm including indexes and output materialization; excludes file IO, sorting and verification'}
    cases=[('problem1_hash_join',2,1000,{'hash_join':lambda r:hash_join(*r)}),('problem4_random_4line',4,1000,{'yannakakis':reduced_chain,'sequential':sequential}),('problem5_selective_4line',4,5000,{'yannakakis':reduced_chain,'sequential':sequential}),('problem7_triangle_tail',10,500,{'generic_join':generic_join,'ghw':ghw,'fhw':fhw})]
    for folder,k,n,algos in cases:
        rs=load(a.data,folder,k,n); entry={'distinct_input_rows':list(map(len,rs))}; report[folder]=entry; ref=None
        for name,fn in algos.items():
            rows,metrics=bench(fn,rs,a.repeats); actual=set(rows); assert len(actual)==len(rows)
            if ref is None: ref=actual; save(a.out/(folder+'.txt'),rows)
            else: assert actual==ref, f'Mismatch: {folder} {name}'
            entry[name]=metrics; print(folder,name,metrics,flush=True)
        if k==4:
            sizes=[]; sequential(rs,sizes); entry['sequential_intermediate_rows']=sizes
        entry['equal_outputs']=True if len(algos)>1 else None
        (a.out/'metrics.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
