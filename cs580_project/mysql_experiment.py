import argparse,json,os,time,statistics
from pathlib import Path
from run import load
from joins import reduced_chain
QUERY='SELECT R1.A1,R1.A2,R2.A3,R3.A4,R4.A5 FROM R1 JOIN R2 ON R1.A2=R2.A2 JOIN R3 ON R2.A3=R3.A3 JOIN R4 ON R3.A4=R4.A4'
def main():
    import mysql.connector
    p=argparse.ArgumentParser(); p.add_argument('data',type=Path); p.add_argument('--out',type=Path,default=Path('results')); p.add_argument('--repeats',type=int,default=5); a=p.parse_args()
    rs=load(a.data,'problem5_selective_4line',4,5000); expected=set(reduced_chain(rs)); a.out.mkdir(parents=True,exist_ok=True)
    conn=mysql.connector.connect(host=os.getenv('MYSQL_HOST','127.0.0.1'),port=int(os.getenv('MYSQL_PORT','3307')),user=os.getenv('MYSQL_USER','root'),password=os.environ['MYSQL_PASSWORD'],database='cs580')
    cur=conn.cursor(); cur.execute('SELECT VERSION()'); version=cur.fetchone()[0]
    for i,r in enumerate(rs,1):
        # Only use the dedicated disposable cs580 database.
        cur.execute(f'DROP TABLE IF EXISTS R{i}'); cur.execute(f'CREATE TABLE R{i} (A{i} BIGINT NOT NULL, A{i+1} BIGINT NOT NULL)'); cur.executemany(f'INSERT INTO R{i} VALUES (%s,%s)',list(r))
    conn.commit(); times=[]
    for _ in range(a.repeats):
        t=time.perf_counter(); cur.execute(QUERY); rows=cur.fetchall(); times.append((time.perf_counter()-t)*1000); assert len(rows)==len(expected) and set(rows)==expected
    cur.execute('EXPLAIN ANALYZE '+QUERY); plan='\n'.join(str(r[0]) for r in cur.fetchall()); (a.out/'mysql_plan.txt').write_text(plan)
    report={'version':version,'rows':len(expected),'equal_outputs':True,'median_client_ms':statistics.median(times),'samples_ms':times,'timing':'execute plus fetch; excludes setup and verification','indexes':'none; input deduplicated before insert'}
    (a.out/'mysql_metrics.json').write_text(json.dumps(report,indent=2)); print(report); print(plan); cur.close(); conn.close()
if __name__=='__main__': main()
