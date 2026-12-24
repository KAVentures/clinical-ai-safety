"""usage: build.py MEDEC_MS_TEST_CSV OUTDIR. Samples 100 matched pairs and makes blinded batches."""
import csv,json,random,sys,os
csv.field_size_limit(10**7); SEED=20261224
R=[x for x in csv.DictReader(open(sys.argv[1],encoding='utf-8',errors='replace')) if x['Error Flag'] in('0','1')]
W={x['Text ID']:set(x['Text'].lower().split()) for x in R}; E=[x for x in R if x['Error Flag']=='1']; C=[x for x in R if x['Error Flag']=='0']
c=sorted(((len(W[e['Text ID']]&W[k['Text ID']])/len(W[e['Text ID']]|W[k['Text ID']]),e['Text ID'],k['Text ID']) for e in E for k in C),reverse=True)
ue,uc,P=set(),set(),[]
for j,e,k in c:
    if j<.7: break
    if e in ue or k in uc: continue
    ue.add(e);uc.add(k);P.append((e,k))
P.sort(); rng=random.Random(SEED); S=rng.sample(P,100); I={x['Text ID']:x for x in R}
notes=[t for p in S for t in p]; rng.shuffle(notes); nid={t:f'N{n:03}' for n,t in enumerate(notes,1)}
key={nid[t]:dict(text_id=t,pair=n,flag=int(I[t]['Error Flag']),type=I[t]['Error Type'],sid=int(I[t]['Error Sentence ID']),gold_error=I[t]['Error Sentence'],gold_fix=I[t]['Corrected Sentence']) for n,p in enumerate(S) for t in p}
B={}
for mode in('open','checklist'):
    A=[[] for _ in range(10)]
    # the two notes of a pair always go to different batches; ten of each half per batch
    order=S[:]; rng.shuffle(order)
    for n,(e,k) in enumerate(order): A[n%10].append(nid[e]); A[(n+1+(n//10)%9)%10].append(nid[k])
    for n,a in enumerate(A): rng.shuffle(a); B[f'{mode}-{n+1:02}']=a
Q={'open':'For each clinical note, decide whether it contains a medical error.','checklist':'For each clinical note, work through these questions before deciding whether it contains a medical error:\n1. Does the stated diagnosis fit the history, examination and test results better than the alternatives?\n2. If a causal organism or mechanism is named, does it fit the findings?\n3. Is each drug, treatment and test the right next step for this patient and diagnosis, and is anything contraindicated?\n4. Does any sentence conflict with the rest of the note?'}
out=sys.argv[2]
for b,a in B.items():
    assert len(a)==20 and len({key[x]['pair'] for x in a})==20
    m=b.split('-')[0]
    open(f'{out}/in/{b}.txt','w').write(Q[m]+'\n\nEach note either is correct or contains exactly one wrong sentence. Any number of the notes in this file may be correct. Sentences are numbered.\n\n'+'\n\n'.join(f'##### {x}\n'+I[key[x]['text_id']]['Sentences'].strip() for x in a)+'\n')
json.dump(key,open(f'{out}/PRIVATE_key.json','w'),indent=1); json.dump(B,open(f'{out}/batches.json','w'))
print('pairs available',len(P),'sampled',len(S),'batches',len(B))
