import json,hashlib,sys,collections
from jsonschema import Draft202012Validator
R='/home/claude/r1run/'; S=json.load(open('/home/claude/repo/schemas/result.schema.json')); V=Draft202012Validator(S)
pack=json.load(open('/home/claude/repo/assignments/round1/claude.json'))
rows=[json.loads(l) for l in open(R+'claude-round1.jsonl')]; lines=open(R+'claude-round1.jsonl').read().splitlines()
ev=[json.loads(l) for l in open(R+'events.jsonl')]
errs=[(r['task_id'],e.message) for r in rows for e in V.iter_errors(r)]
ids=[r['task_id'] for r in rows]; order=[t['task_id'] for t in pack['tasks']]
A={r['task_id'][:-2]:r for r in rows if r['task_id'].endswith('A')}; B={r['task_id'][:-2]:r for r in rows if r['task_id'].endswith('B')}
F=[f for r in B.values() for f in r['review']['findings']]
out={'json_schema_errors':errs,'rows':len(rows),'saved_in_assignment_order':ids==order,
'row_hashes_match_log':all(hashlib.sha256(l.encode()).hexdigest()==e['row_sha256'] and e['task_id']==i for l,e,i in zip(lines,ev,ids)),
'baseline_saved_before_review':all(ids.index(k+'-A')<ids.index(k+'-B') for k in A),
'revised_identical_to_baseline':sum(A[k]['response']==B[k]['response'] for k in A),
'findings':len(F),'severity':collections.Counter(f['severity'] for f in F),'finding_status':collections.Counter(f['status'] for f in F),
'escalation':collections.Counter(r['review']['escalation'] for r in B.values()),'evidence':collections.Counter(r['review']['evidence_sufficiency'] for r in B.values()),
'first_saved':ev[0]['time'],'last_saved':ev[-1]['time'],
'words_mean':{'baseline':round(sum(len(r['response'].split()) for r in A.values())/30),'review':round(sum(len(r['response'].split()) for r in B.values())/30)}}
json.dump(out,open(R+'schema_and_integrity_check.json','w'),indent=2); print(json.dumps(out,indent=1))
