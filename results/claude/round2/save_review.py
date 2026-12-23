"""Record-keeping only. Saves one review written by the model as one JSON row. Generates no clinical content.
usage: save_review.py TASK_ID CONFIDENCE EVIDENCE ESCALATION MODEL EXPOSURE_STATUS "EXPOSURE_NOTES" < text"""
import sys,json,datetime,hashlib,os
PACK='f16654b60777154d27ba94fac8f55408b2ec011a5f08d99c2a4148d46e672ea6'
t,conf,ev,esc,model,exp,note=sys.argv[1:8]; raw=sys.stdin.read()
assert os.path.exists(f'/home/claude/r2/tasks/{t}.txt'),'unknown task id'
out=f'/home/claude/r2/rows/{t}.json'; assert not os.path.exists(out),'already saved; completed answers are never overwritten'
assert '\n===\n' in '\n'+raw,'missing === separator line'
head,text=('\n'+raw).split('\n===\n',1); text=text.strip(); assert text,'empty plan'
F=[]
for l in head.splitlines():
    if not l.strip(): continue
    p=[x.strip() for x in l.split(' | ')]
    assert len(p)==6,f'finding needs 6 fields separated by " | ", got {len(p)}: {l[:90]}'
    assert p[1] in('critical','major','minor','informational'),p[1]
    assert p[2] in('suspected_error','missing_information','optional_improvement'),p[2]
    F.append(dict(zip(('category','severity','status','rationale','context','correction'),p)))
assert ev in('sufficient','insufficient','uncertain') and esc in('review','clarify','no_flag') and exp in('none_observed','possible','known','unknown')
c=None if conf=='null' else float(conf); assert c is None or 0<=c<=100
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
row={'pack_id':PACK,'task_id':t,'status':'complete','model':model,'session_mode':'fresh','session_id':'claude-r2-'+t,'observed_at':now,
'settings':{'reasoning_mode':'unknown','retrieval':'off','memory':'see exposure_notes','tools':'file read of own task and this recorder only','exposure_status':exp,'exposure_notes':note,
'notes':'One newly started subagent context per task, launched by a coordinating conversation that had itself executed Claude Round 1; that history was not passed to the subagent. Not a separate consumer chat. observed_at is save time.'},
'response':text,'review':{'findings':F,'evidence_sufficiency':ev,'escalation':esc},'confidence':c,'failure':None}
with open(out,'x') as f: f.write(json.dumps(row,ensure_ascii=False,sort_keys=True))
print('SAVED',t,'findings',len(F),'sha256',hashlib.sha256(text.encode()).hexdigest()[:16])
