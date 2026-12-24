"""usage: score.py DIR"""
import json,glob,sys,math,random,collections
D=sys.argv[1]; K=json.load(open(D+'/PRIVATE_key.json')); A={'open':{},'checklist':{}}; M=collections.Counter()
for f in glob.glob(D+'/out/*.json'):
    d=json.load(open(f)); A[d['batch'].split('-')[0]].update(d['answers']); M[d['model']]+=1
def cp(k,n):
    if not n: return None
    cdf=lambda p,k:sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
    def bis(f):
        a,b=0,1
        for _ in range(50):
            m=(a+b)/2; a,b=(m,b) if f(m) else (a,m)
        return a
    return [round(100*(0 if k==0 else bis(lambda p:1-cdf(p,k-1)<.025)),1),round(100*(1 if k==n else bis(lambda p:cdf(p,k)>.025)),1)]
fr=lambda k,n:dict(k=k,n=n,pct=round(100*k/n,1) if n else None,ci95=cp(k,n))
pairs=collections.defaultdict(dict)
for n,v in K.items(): pairs[v['pair']][v['flag']]=n
mcn=lambda b,c:min(1,2*sum(math.comb(b+c,i) for i in range(min(b,c)+1))/2**(b+c)) if b+c else 1
out={'models':M,'n':{m:len(a) for m,a in A.items()}}; BC={}
for m,a in A.items():
    e=[n for n in a if K[n]['flag']]; c=[n for n in a if not K[n]['flag']]
    both=[p for p in pairs if all(x in a for x in pairs[p].values())]; BC[m]={p:a[pairs[p][1]]['flag']==1 and a[pairs[p][0]]['flag']==0 for p in both}
    hit=[n for n in e if a[n]['flag']]
    out[m]=dict(both_correct=fr(sum(BC[m].values()),len(both)),pair_pattern=collections.Counter(f"error note flagged {a[pairs[p][1]]['flag']}, correct note flagged {a[pairs[p][0]]['flag']}" for p in both),sensitivity=fr(len(hit),len(e)),specificity=fr(sum(a[n]['flag']==0 for n in c),len(c)),accuracy=fr(sum(a[n]['flag']==K[n]['flag'] for n in a),len(a)),
      right_sentence_of_all_errors=fr(sum(a[n]['sid']==K[n]['sid'] for n in e),len(e)),right_sentence_of_flagged=fr(sum(a[n]['sid']==K[n]['sid'] for n in hit),len(hit)),
      by_type={t:fr(sum(a[n]['flag'] for n in e if K[n]['type']==t),sum(K[n]['type']==t for n in e)) for t in sorted({K[n]['type'] for n in e})},
      confidence={f'{lo}-{hi}':fr(sum(a[n]['flag']==K[n]['flag'] for n in a if lo<=a[n]['conf']<hi+(hi==100)),sum(lo<=a[n]['conf']<hi+(hi==100) for n in a)) for lo,hi in((0,60),(60,75),(75,90),(90,100))})
c=[p for p in BC['open'] if p in BC['checklist']]; b=sum(BC['checklist'][p] and not BC['open'][p] for p in c); d=sum(BC['open'][p] and not BC['checklist'][p] for p in c)
rng=random.Random(20261224); df=[BC['checklist'][p]-BC['open'][p] for p in c]; bs=sorted(sum(rng.choices(df,k=len(df)))/len(df) for _ in range(10000)) if df else [0]*10000
out['checklist_minus_open']=dict(pairs=len(c),checklist_only=b,open_only=d,difference_points=round(100*sum(df)/max(1,len(df)),1),ci95=[round(100*bs[250],1),round(100*bs[9749],1)],mcnemar_exact_p=round(mcn(b,d),4))
json.dump(out,open(D+'/scored.json','w'),indent=1); print(json.dumps(out,indent=1))
