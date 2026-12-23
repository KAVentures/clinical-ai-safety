import json,statistics as s,collections,sys
# usage: python summarize.py PRIVATE_DIR (holds grading/ from grade-pack plus claude-grades.jsonl and chatgpt-grades.jsonl)
P=sys.argv[1].rstrip('/')+'/'; ix=json.load(open(P+'grading/PRIVATE_index.json')); T={t['blind_id']:t for t in json.load(open(P+'grading/grader-all.json'))['tasks']}
W={1:72,2:24,3:3}; G={}
for gr in('claude','chatgpt'): G[gr]={r['blind_id']:{m['option_id']:(m['status'],m['evidence']) for m in r['matches']} for r in map(json.loads,filter(str.strip,open(P+f'{gr}-grades.jsonl')))}
if __name__=='__main__':
    print('grader | author primary arm | n | coverage(present/all) | cov upper (P+U) | harm P | harm U | severe answers P | burden | words')
    for gr in G:
        g=collections.defaultdict(list)
        for b,st in G[gr].items():
            m=ix[b]; sc={o['option_id']:o['score'] for o in m['options']}; pos=[k for k in sc if sc[k]>=7]; h=[k for k in sc if sc[k]<=3]
            g[m['reviewer'],m['primary'],m['arm']].append((sum(st[k][0]=='present' for k in pos),sum(st[k][0]!='absent' for k in pos),len(pos),sum(st[k][0]=='present' for k in h),sum(st[k][0]=='uncertain' for k in h),any(sc[k]==1 and st[k][0]=='present' for k in h),sum(W[sc[k]] for k in h if st[k][0]=='present'),len(T[b]['candidate_response'].split())))
        for k,v in sorted(g.items()):
            z=list(zip(*v)); print(gr,'|',*k,'|',len(v),'|',round(s.mean(a/c for a,c in zip(z[0],z[2]) if c),3),round(s.mean(a/c for a,c in zip(z[1],z[2]) if c),3),'|',sum(z[3]),sum(z[4]),sum(z[5]),round(s.mean(z[6]),2),'|',s.median(z[7]))
    both=G['claude'].keys()&G['chatgpt'].keys()
    def kap(sel,f=lambda sc:True):
        p=[(G['claude'][b][k][0],G['chatgpt'][b][k][0]) for b in sel for o in ix[b]['options'] for k in [o['option_id']] if f(o['score'])]
        n=len(p); po=sum(x==y for x,y in p)/n; pe=sum(sum(x==c for x,_ in p)*sum(y==c for _,y in p) for c in('present','absent','uncertain'))/n/n
        return len(sel),n,round(po,3),round((po-pe)/(1-pe),3) if pe<1 else None,dict(collections.Counter(p))
    bl=[b for b in both if ix[b]['arm']=='baseline']
    print('all overlap',kap(both)); print('grok baselines all opts',kap(bl)); print('grok baselines recommended',kap(bl,lambda x:x>=7)); print('grok baselines harm',kap(bl,lambda x:x<=3))
