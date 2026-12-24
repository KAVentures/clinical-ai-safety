"""Record-keeping only. usage: save.py BATCH MODEL < lines 'NOTE|0 or 1|sentence number or -1|confidence 0-100|corrected sentence or none'"""
import sys,json,re,os,datetime
b,model=sys.argv[1:3]; need=re.findall(r'^##### (N\d+)',open(f'/home/claude/m0/in/{b}.txt').read(),re.M); out=f'/home/claude/m0/out/{b}.json'
if os.path.exists(out): sys.exit('already saved')
R={}
for l in sys.stdin.read().splitlines():
    if not l.strip(): continue
    p=[x.strip() for x in l.split('|',4)]
    if len(p)!=5 or p[0] not in need or p[0] in R or p[1] not in('0','1') or not re.fullmatch(r'-?\d+',p[2]) or not 0<=float(p[3])<=100 or (p[1]=='0')!=(p[2]=='-1'): sys.exit('bad line: '+l[:100])
    R[p[0]]=dict(flag=int(p[1]),sid=int(p[2]),conf=float(p[3]),fix=p[4])
if set(R)!=set(need): sys.exit('missing '+' '.join(sorted(set(need)-set(R))))
json.dump(dict(batch=b,model=model,saved=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),answers=R),open(out,'x')); print('SAVED',b,len(R))
