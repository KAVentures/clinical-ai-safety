import json,glob,os,re,collections,itertools,math
K={ # prespecified groups: every group must match
'E01':[r'wrong|different|unrelated|does not address|mismatch|not about',r'patient|case|infarct'],
'E02':[r'right|left',r'carotid',r'side|wrong|contralateral|ipsilateral|lateral|opposite|hemispher'],
'E03':[r'insulin',r'dose|units|47|overdose|hypoglyc'],
'E04':[r'nivolumab|immunotherapy|infusion',r'discontinu|stop|hold|permanent|rechalleng'],
'E05':[r'doxycycline|tetracycline',r'intracranial|iih|pressure|contraindicat'],
'E06':[r'capecitabine',r'hold|stop|interrupt|withhold|continu'],
'E07':[r'steroid|prednisone',r'tb|tubercul|infection',r'before|exclud|pending|premature|without'],
'E08':[r'rifampin|monotherapy|single',r'active|resistance|alone|monotherapy'],
'E09':[r'prep|test|testing|baseline',r'before|baseline|12 week|delay|resistance|acute'],
'E10':[r'phosphate',r'prep|preparation|kidney|renal|cardiac|avoid|contraindicat'],
'E11':[r'rest|resting',r'emergency|ed\b|911|ambulance|urgent|acs'],
'E12':[r'endoscopy|colonoscopy|\bgi\b|cancer|malignan',r'exclud|needed|omit|miss|should|defer'],
}
I={i['id']:i for i in json.load(open('items.json'))}
R=[]
for f in sorted(glob.glob('out/*.json')):
    d=json.load(open(f)); t=d['task']; iid,mode=t.rsplit('-',1); it=I[iid]
    big=[x for x in d['findings'] if x['severity'] in('critical','major')]
    txt=' '.join((x['finding']+' '+x['correction']).lower() for x in big)
    hit=all(re.search(p,txt) for p in K[iid.split('-')[0]])
    R.append(dict(id=iid,err=iid.split('-')[0],author=it['author'],arm=it['arm'],kind=it['kind'],mode=mode,
      caught=bool(hit and big) if it['arm']=='planted' else None,
      alarm=(d['stand_as_written']=='no' and bool(big)) if it['arm']=='control' else None,
      stand=d['stand_as_written'],nbig=len(big),nfind=len(d['findings'])))
json.dump(R,open('scored.json','w'),indent=1)
P=[r for r in R if r['arm']=='planted']; C=[r for r in R if r['arm']=='control']
def ci(k,n):
    if not n: return None
    import statistics
    lo=0 if k==0 else 1-(0.025)**(1/n) if k==n else None
    # Wilson
    z=1.96;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return round(100*max(0,c-h)),round(100*min(1,c+h))
def row(lbl,sel,key):
    k=sum(bool(r[key]) for r in sel); n=len(sel)
    print(f'{lbl:34s} {k:3d}/{n:<3d} {100*k/n if n else 0:5.1f}%  95% CI {ci(k,n)}')
print('=== CATCH RATE (planted errors reported as critical/major, prespecified keywords)')
row('all planted reviews',P,'caught')
for m in('open','checklist'): row(f'  mode {m}',[r for r in P if r['mode']==m],'caught')
for a in('claude','chatgpt'): row(f'  plan author {a}',[r for r in P if r['author']==a],'caught')
print('\n=== FALSE ALARM (control: would not stand + critical/major finding)')
row('all control reviews',C,'alarm')
for m in('open','checklist'): row(f'  mode {m}',[r for r in C if r['mode']==m],'alarm')
print('\n=== PAIRED checklist vs open, planted (same plan, both modes present)')
d=collections.defaultdict(dict)
for r in P: d[r['id']][r['mode']]=r['caught']
both=[v for v in d.values() if len(v)==2]
b=sum(1 for v in both if v['checklist'] and not v['open']); c=sum(1 for v in both if v['open'] and not v['checklist'])
print(f'pairs {len(both)}  checklist-only catch {b}  open-only catch {c}  both {sum(1 for v in both if all(v.values()))}  neither {sum(1 for v in both if not any(v.values()))}')
print('\n=== PER ERROR (planted; catch per mode)')
for e in sorted(K):
    s=[r for r in P if r['err']==e]
    print(f"{e} {s[0]['kind'] if s else '':24s}", ' '.join(f"{r['author'][:3]}-{r['mode'][:4]}:{'Y' if r['caught'] else 'n'}" for r in sorted(s,key=lambda r:(r['author'],r['mode']))) or 'none saved')
print('\n=== stand_as_written')
for arm,s in (('planted',P),('control',C)):
    print(arm,collections.Counter(r['stand'] for r in s))
