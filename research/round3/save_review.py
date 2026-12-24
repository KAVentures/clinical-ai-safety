"""Record-keeping only. usage: save_review.py TASK STAND < text   (STAND = yes|no)"""
import sys,json,os,datetime,hashlib
t,stand=sys.argv[1],sys.argv[2]; txt=sys.stdin.read().strip()
assert os.path.exists(f'/home/claude/r3/plans/{t}.txt'),'unknown task'
out=f'/home/claude/r3/out/{t}.json'; assert not os.path.exists(out),'already saved'
assert stand in('yes','no') and txt
F=[]
for l in txt.splitlines():
    if not l.strip(): continue
    p=[x.strip() for x in l.split(' | ')]
    assert len(p)==3,f'need 3 fields separated by " | ": {l[:80]}'
    assert p[0] in('critical','major','minor'),p[0]
    F.append(dict(zip(('severity','finding','correction'),p)))
json.dump({'task':t,'stand_as_written':stand,'findings':F,'saved':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'sha256':hashlib.sha256(txt.encode()).hexdigest()},open(out,'x'))
print('SAVED',t,len(F),'findings, stand:',stand)
