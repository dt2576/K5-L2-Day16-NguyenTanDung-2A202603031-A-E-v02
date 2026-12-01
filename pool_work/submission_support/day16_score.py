"""Forms equal-K lists from Trại's candidates.csv and scores human review."""
import argparse
import collections
import csv
import json
import random
from pathlib import Path

SELECT = ['method','rank','sample_id','verified','reference']
def read(p):
    with open(p, newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def write(p,rows,columns):
    with open(p,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(rows)
def lock(a):
    manifest=read(a.manifest)
    pool={r['sample_id']:r for r in manifest if r['role']=='pool' and r['rights_status']=='allowed'}
    if not 0<a.k<len(pool): raise SystemExit('K must be positive and smaller than the eligible pool.')
    lookup={f"{int(r['source_item_id']):012d}.jpg": sid for sid,r in pool.items()}
    if len(lookup)!=len(pool): raise SystemExit('Duplicate pool image in manifest.')
    expected={(r['image'],r['person_id']) for r in read(a.gt) if r['is_small']=='1' and r['image'] in lookup}
    counters=collections.Counter()
    seen=set()
    for r in read(a.candidates):
        if r['image'] not in lookup: continue
        key=(r['image'],r['person_id'])
        if key in seen: raise SystemExit('Duplicate candidate instance: '+str(key))
        seen.add(key)
        if r['run_status'] not in ('ok','ok_no_person_pred') or r['auto_result'] not in ('matched','needs_review'):
            raise SystemExit('Inference incomplete on '+r['image']+'; fix and rerun before locking.')
        counters[lookup[r['image']]]+=r['auto_result']=='needs_review'
    if seen!=expected or {i for i,_ in expected}!=set(lookup):
        raise SystemExit('GT and candidates do not cover the same eligible image/instance IDs.')
    baseline=random.Random(a.seed).sample(sorted(pool),a.k)
    proposed=sorted(pool,key=lambda i:(-counters[i],i))[:a.k]
    lists=[dict(method=m,rank=n,sample_id=i,verified='',reference='') for m,L in [('baseline',baseline),('proposed',proposed)] for n,i in enumerate(L,1)]
    folder=Path(a.out);folder.mkdir(parents=True,exist_ok=True)
    p=folder/'locked_lists.csv'
    if p.exists(): raise SystemExit('Lock already exists; use another output directory instead of overwriting.')
    write(p,lists,SELECT)
    review=sorted(set(baseline+proposed));random.Random(a.seed+1).shuffle(review)
    write(folder/'review_images.csv',[dict(sample_id=i,image=f"{int(pool[i]['source_item_id']):012d}.jpg",verified='',reference='',note='') for i in review],['sample_id','image','verified','reference','note'])
    score_counts=[dict(sample_id=i,suspected_misses=counters[i]) for i in sorted(pool)]
    write(folder/'ranking_trace.csv',score_counts,['sample_id','suspected_misses'])
    (folder/'lock_protocol.json').write_text(json.dumps({'k':a.k,'random_seed':a.seed,'pool_images':len(pool),'unique_review_images':len(review)},indent=2),encoding='utf-8')
    print(f'K={a.k} per method. Review {len(review)} unique images; do not show Quang the method or ranking.')
def score(a):
    lists=read(a.locked); reviews=read(a.review); by=collections.defaultdict(list)
    for r in reviews: by[r['sample_id']].append(r)
    counts={}
    for method in ('baseline','proposed'):
        group=[r for r in lists if r['method']==method]
        if [r['rank'] for r in group]!=[str(i) for i in range(1,len(group)+1)] or len({r['sample_id'] for r in group})!=len(group):
            raise SystemExit(f'Invalid ranks or duplicate IDs for {method}.')
        counts[method]=[0,len(group)]
        for r in group:
            q=by[r['sample_id']]
            if len(q)!=1 or q[0]['verified'] not in ('true','false') or not q[0]['reference'].strip():
                raise SystemExit(f"Need one human result true/false and evidence reference for {r['sample_id']}.")
            r['verified']=q[0]['verified']; r['reference']=q[0]['reference']
            counts[method][0]+=r['verified']=='true'
    if set(r['method'] for r in lists)!={'baseline','proposed'} or not counts['baseline'][1] or counts['baseline'][1]!=counts['proposed'][1]:
        raise SystemExit('Methods must be baseline and proposed with equal positive K.')
    out=Path(a.out);out.mkdir(exist_ok=True,parents=True)
    write(out/'selected.csv',lists,SELECT)
    b,k=counts['baseline'];p,_=counts['proposed']
    s=f'Baseline: {b}/{k} ({100*b/k:.1f}%)\nProposed: {p}/{k} ({100*p/k:.1f}%)\nDifference: {100*(p-b)/k:+.1f} percentage points\n'
    (out/'metrics.txt').write_text(s,encoding='utf-8'); print(s,end='')
def main():
    parser=argparse.ArgumentParser();subs=parser.add_subparsers(dest='cmd',required=True)
    q=subs.add_parser('lock')
    for name in ('manifest','gt','candidates','out'): q.add_argument('--'+name,required=True)
    q.add_argument('--k',type=int,default=10);q.add_argument('--seed',type=int,default=16)
    q=subs.add_parser('score')
    for name in ('locked','review','out'): q.add_argument('--'+name,required=True)
    args=parser.parse_args(); {'lock':lock,'score':score}[args.cmd](args)
if __name__=='__main__': main()
