import json,glob,re,collections,math,sys
# usage: compare.py INPUT_DIR (made by build.py). Run from stage0_medec/.
D=sys.argv[1].rstrip('/')+'/'; K=json.load(open('key.json'))
order=[n for i in range(1,11) for n in re.findall(r'^##### (N\d+)',open(f'{D}in/open-{i:02}.txt').read(),re.M)]
def rd(L):
    R={}
    for l in L:
        if l.strip():
            p=[x.strip() for x in l.split('|',4)]; assert p[0] not in R; R[p[0]]=dict(flag=int(p[1]),sid=int(p[2]),conf=float(p[3]),fix=p[4])
    return R
C={'open':{},'checklist':{}}
for f in glob.glob('answers/claude/*.json'):
    d=json.load(open(f)); C[d['batch'].split('-')[0]].update(d['answers'])
G=rd([l for f in sorted(glob.glob('answers/chatgpt/open-*.csv')) for l in open(f)]); gl=[l for l in open('answers/grok/all_medec_results.csv') if l.strip()]; X=rd(gl[:200])
assert set(G)==set(K)==set(X) and list(G)==order
def cp(k,n):
    cdf=lambda p,k:sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
    def bis(f):
        a,b=0,1
        for _ in range(50):
            m=(a+b)/2; a,b=(m,b) if f(m) else (a,m)
        return a
    return (round(100*(0 if k==0 else bis(lambda p:1-cdf(p,k-1)<.025)),1),round(100*(1 if k==n else bis(lambda p:cdf(p,k)>.025)),1))
P=collections.defaultdict(dict)
for n,v in K.items(): P[v['pair']][v['flag']]=n
def rep(name,A,S):
    e=[n for n in S if K[n]['flag']]; c=[n for n in S if not K[n]['flag']]; ps=[p for p in P.values() if p[0] in S and p[1] in S]; b=sum(A[p[1]]['flag']==1 and A[p[0]]['flag']==0 for p in ps); s=sum(A[n]['flag'] for n in e); t=sum(1-A[n]['flag'] for n in c)
    print(f'{name:34s} pairs {b}/{len(ps)} {cp(b,len(ps)) if ps else ""} | caught {s}/{len(e)} {cp(s,len(e))} | clean ok {t}/{len(c)} {cp(t,len(c))} | right sentence {sum(A[n]["sid"]==K[n]["sid"] for n in e)}/{len(e)} | acc {100*(s+t)/len(S):.1f}')
ok=lambda A,n:A[n]['flag']==K[n]['flag']
al=set(order); f6=set(order[:120]); rest=al-f6
for nm,A in(('Claude open',C['open']),('Claude checklist',C['checklist']),('ChatGPT open',G)): rep(nm,A,al)
print('-- Grok'); rep('Grok all 200 as sent',X,al); rep('Grok files 1-6',X,f6); rep('Grok files 7-10',X,rest)
for nm,A in(('Claude open',C['open']),('ChatGPT open',G)): rep(nm+' files 1-6',A,f6)
pos={n:i for i,n in enumerate(order)}; first={min(p.values(),key=pos.get) for p in P.values()}
print('-- pair exposure'); 
for nm,A in(('ChatGPT',G),('Claude open',C['open'])): rep(nm+' first-seen of pair',A,first); rep(nm+' second-seen',A,al-first)
cw=[n for n in K if not ok(C['open'],n) and not ok(C['checklist'],n)]
print('-- Claude wrong twice',len(cw),'missed errors',sum(K[n]['flag'] for n in cw)); 
for n in cw: print(n,'gold',K[n]['flag'],'GPT right' if ok(G,n) else 'GPT wrong','conf',G[n]['conf'],'second-seen' if n not in first else 'first','| Grok',('right' if ok(X,n) else 'wrong') if n in f6 else 'n/a','|',K[n]['gold_error'][:70])
O=C['open'];print('-- 2x2 Claude open vs GPT (correct)',collections.Counter((ok(O,n),ok(G,n)) for n in K))
print('   first-seen only',collections.Counter((ok(O,n),ok(G,n)) for n in first))
def team(nm,f,S=al): 
    A={n:dict(flag=f(n),sid=-1) for n in S}; e=[n for n in S if K[n]['flag']];c=[n for n in S if not K[n]['flag']]; print(f'{nm:42s} caught {sum(A[n]["flag"] for n in e)}/{len(e)} false alarms {sum(A[n]["flag"] for n in c)}/{len(c)} acc {100*sum(A[n]["flag"]==K[n]["flag"] for n in S)/len(S):.1f}')
team('Claude open OR Claude checklist',lambda n:O[n]['flag']|C['checklist'][n]['flag']); team('Claude open OR ChatGPT',lambda n:O[n]['flag']|G[n]['flag']); team('ChatGPT OR Claude (first-seen)',lambda n:O[n]['flag']|G[n]['flag'],first); team('Claude OR Claude chk (first-seen)',lambda n:O[n]['flag']|C['checklist'][n]['flag'],first)
for nm,B in(('Claude open vs checklist',C['checklist']),('Claude open vs ChatGPT',G)):
    ag=[n for n in K if O[n]['flag']==B[n]['flag']]; di=[n for n in K if n not in ag]; w=[n for n in K if not ok(O,n)]
    print(nm,'agree',len(ag),'right when agree',sum(ok(O,n) for n in ag),'| disagree',len(di),'| share of Claude-open errors exposed by disagreement',sum(n in di for n in w),'/',len(w))
print('GPT confidence',[(lo,sum(ok(G,n) for n in K if lo<=G[n]['conf']<hi),sum(lo<=G[n]['conf']<hi for n in K)) for lo,hi in((0,75),(75,90),(90,95),(95,101))])
D2=[l.split('|') for l in gl[200:]]; print('Grok second half: rows',len(D2),'unique',len({r[0] for r in D2}),'same flag as first half',sum(int(r[1])==X[r[0]]['flag'] for r in D2))
b=sum(ok(G,n) and not ok(O,n) for n in K);c=sum(ok(O,n) and not ok(G,n) for n in K);print('mcnemar p',min(1,2*sum(math.comb(b+c,i) for i in range(min(b,c)+1))/2**(b+c)))
