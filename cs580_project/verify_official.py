import argparse,hashlib,json,sqlite3
from pathlib import Path
from joins import hash_join,generic_join,index,SCHEMAS
parser = argparse.ArgumentParser(description='Verify input manifests and saved join outputs using SQLite.')
parser.add_argument('data', type=Path, nargs='?', default=Path('../data'))
parser.add_argument('--results', type=Path, default=Path('results'))
parser.add_argument('--write-report', action='store_true')
args = parser.parse_args()
root, results = args.data, args.results
checks = {}
folders = ['problem1_hash_join', 'problem4_random_4line',
           'problem5_selective_4line', 'problem7_triangle_tail']
for name in folders:
    folder = root / name
    meta=json.loads((folder/'schema.json').read_text()); db=sqlite3.connect(':memory:'); attrs=[]; tables=[]; rs=[]
    for i,r in enumerate(meta['relations'],1):
        p=folder/r['file']; raw=p.read_bytes(); assert hashlib.sha256(raw).hexdigest()==r['sha256']; rows=[tuple(map(int,l.split())) for l in raw.splitlines()]; assert len(rows)==r['rows']==len(set(rows)); assert all(len(t)==2 for t in rows); rs.append(set(rows)); a,b=r['attributes']; table=f'R{i}'; tables.append(table); attrs.extend(x for x in (a,b) if x not in attrs); db.execute(f'CREATE TABLE {table} ({a} INTEGER, {b} INTEGER, PRIMARY KEY ({a},{b}))'); db.executemany(f'INSERT INTO {table} VALUES (?,?)',rows); db.execute(f'CREATE INDEX ix{i} ON {table} ({b})')
    query = 'SELECT ' + ','.join(attrs) + ' FROM ' + ' NATURAL JOIN '.join(tables)
    actual = set(db.execute(query))
    saved = [tuple(map(int, line.split())) for line in
             (results / (folder.name + '.txt')).read_text().splitlines()]
    assert len(saved) == len(actual) and set(saved) == actual, folder.name
    checks[folder.name] = {'rows': len(actual), 'sha256_and_unique_counts_verified': True,
                           'sqlite_exact_match': True, 'query': query}
    db.close()
    if len(rs)==10:
        triangle=generic_join(rs[:3],SCHEMAS[:3]); checks[folder.name]['binary_triangle_candidates']=len(hash_join(rs[0],rs[1])); checks[folder.name]['triangle_rows']=len(triangle)
    if len(rs) in (4,10):
        chain=[triangle,*rs[3:]] if len(rs)==10 else rs; chain=[list(r) for r in chain]; before=list(map(len,chain))
        for i in range(len(chain)-2,-1,-1):
            keys={r[0] for r in chain[i+1]}; chain[i]=[r for r in chain[i] if r[-1] in keys]
        for i in range(1,len(chain)):
            keys={r[-1] for r in chain[i-1]}; chain[i]=[r for r in chain[i] if r[0] in keys]
        checks[folder.name]['before_reduction']=before; checks[folder.name]['after_reduction']=list(map(len,chain))
if args.write_report:
    (results / 'verification.json').write_text(json.dumps(checks, indent=2))
print(json.dumps(checks, indent=2))
