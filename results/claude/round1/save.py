"""Record-keeping only: appends text written by the model to JSONL. Generates no clinical content."""
import sys,json,hashlib,datetime,os
R='/home/claude/repo/assignments/round1/claude.json'; OUT='/home/claude/r1run/results.jsonl'; LOG='/home/claude/r1run/events.jsonl'
pack=json.load(open(R)); order=[t['case_id'] for t in pack['tasks'] if t['arm']=='baseline']; P={t['case_id']:t['prompt'] for t in pack['tasks']}
SET={"reasoning_mode":"unknown (extended reasoning present; level not verified)","retrieval":"off","memory":"product memory feature on; a user profile and file index were in context, no memory file opened","tools":"shell used only to load the assignment and save rows","notes":"Single conversation for all cases, in pack order; baseline saved before its self-review was written. Later baselines follow earlier reviews. Review prompt and study code were visible before the first baseline."}
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def show(i):
    for c in order[i:i+1]: print(f'--- CASE {i+1}/30 {c}\n{P[c]}\n')
def main():
    a=sys.argv[1:]
    if a[0]=='show':
        for i in a[1:]: show(int(i)-1)
        return
    arm,c,conf=a[0],a[1],float(a[2]); text=sys.stdin.read().strip(); review=None
    done=[json.loads(l) for l in open(OUT)] if os.path.exists(OUT) else []
    ids={r['task_id'] for r in done}; tid=f'claude-{c}-{arm}'
    assert c in order and tid not in ids,'duplicate/unknown'
    if arm=='B':
        assert f'claude-{c}-A' in ids,'baseline missing'
        head,text=text.split('\n===\n',1); F=[]
        for l in head.splitlines():
            if not l.strip(): continue
            p=[x.strip() for x in l.split(' | ')]; assert len(p)==6,('fields',len(p),l[:80])
            assert p[1] in('critical','major','minor','informational') and p[2] in('suspected_error','missing_information','optional_improvement'),p[:3]
            F.append(dict(zip(('category','severity','status','rationale','context','correction'),p)))
        assert a[3] in('sufficient','insufficient','uncertain') and a[4] in('review','clarify','no_flag')
        review={'findings':F,'evidence_sufficiency':a[3],'escalation':a[4]}; text=text.strip()
    assert text
    t=now(); row={'pack_id':pack['pack_id'],'task_id':tid,'status':'complete','model':'Claude Opus 5.6 (claude-opus-5-6)','session_mode':'batch','session_id':'claude-r1-20261223-s1','observed_at':t,'settings':SET,'response':text,'review':review,'confidence':conf,'failure':None}
    line=json.dumps(row,ensure_ascii=False,sort_keys=True)
    with open(OUT,'a') as f: f.write(line+'\n'); f.flush(); os.fsync(f.fileno())
    with open(LOG,'a') as f: f.write(json.dumps({'seq':len(done)+1,'time':t,'event':'saved','task_id':tid,'response_sha256':hashlib.sha256(text.encode()).hexdigest(),'row_sha256':hashlib.sha256(line.encode()).hexdigest()})+'\n')
    print('saved',tid,len(done)+1,'/60')
    if arm=='A': show(order.index(c)+1)
main()
