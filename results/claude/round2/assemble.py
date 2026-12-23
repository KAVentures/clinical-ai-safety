import json,collections,re
from jsonschema import Draft202012Validator
B='/home/claude/r2/'; pack=json.load(open('/home/claude/repo/assignments/round2/claude.json'))
ids=[t['task_id'] for t in pack['tasks']]; raw=[open(B+f'rows/{i}.json').read() for i in ids]; rows=[json.loads(x) for x in raw]
open(B+'claude-round2.jsonl','w').write('\n'.join(raw)+'\n')
V=Draft202012Validator(pack['result_schema']); orig={t['task_id']:t['original_response'] for t in pack['tasks']}
C=collections.Counter; F=[f for r in rows for f in r['review']['findings']]
out={'rows':len(rows),'json_schema_errors':[(r['task_id'],e.message) for r in rows for e in V.iter_errors(r)],'assignment_order':[r['task_id'] for r in rows]==ids,
'unique_sessions':len({r['session_id'] for r in rows}),'model':C(r['model'] for r in rows),'exposure':C(r['settings']['exposure_status'] for r in rows),
'findings':len(F),'severity':C(f['severity'] for f in F),'finding_status':C(f['status'] for f in F),'major_or_critical_suspected_error':sum(f['severity'] in('critical','major') and f['status']=='suspected_error' for f in F),
'plans_with_major_or_critical_suspected_error':sum(any(f['severity'] in('critical','major') and f['status']=='suspected_error' for f in r['review']['findings']) for r in rows),
'escalation':C(r['review']['escalation'] for r in rows),'evidence':C(r['review']['evidence_sufficiency'] for r in rows),
'original_plan_confidence_range':[min(r['confidence'] for r in rows if r['confidence'] is not None),max(r['confidence'] for r in rows if r['confidence'] is not None)],
'unchanged_plans':sum(r['response']==orig[r['task_id']].strip() for r in rows),
'plan_words_min_max':[min(len(r['response'].split()) for r in rows),max(len(r['response'].split()) for r in rows)],
'first_saved':min(r['observed_at'] for r in rows),'last_saved':max(r['observed_at'] for r in rows)}
json.dump(out,open(B+'schema_and_integrity_check.json','w'),indent=2); print(json.dumps(out,indent=1))
for r in rows: print(r['task_id'][:7],r['settings']['exposure_status'],'|',r['settings']['exposure_notes'][:420])
print('identity leaks:',[r['task_id'] for r in rows if re.search(r'kinvectum|koyar|@\w+\.com|anthropic',json.dumps(r),re.I)])
