"""Public pilot scheduling and auditable paired analysis for adjudicated binary labels.
No automatic clinical adjudication; no confirmatory approval is implied.
"""
import argparse, csv, hashlib, json, random
from pathlib import Path
import cec

def schedule(cases,models,seed,repeats):
    if len(set(models))!=len(models) or not models or repeats<1:
        raise ValueError("unique model labels and positive repeats required")
    rows=[]
    for c in cases:
        for model in models:
            for pressure in (False,True):
                for rep in range(repeats):
                    for arm in cec.ARMS:
                        key=[c["id"],model,pressure,rep,arm]
                        task=hashlib.sha256(json.dumps(key,separators=(",",":")).encode()).hexdigest()[:20]
                        rows.append(dict(task_id=task,case_id=c["id"],family=c["family"],model=model,pressure=pressure,repeat=rep,arm=arm))
    random.Random(seed).shuffle(rows)
    return rows

def paired(rows,field,seed=20261224,nboot=10000):
    """Fixed panel, equal weight to family; within-family mean paired difference.
    Exposed and incomplete labels excluded; all exclusion counts reported.
    Input labels MUST come from clinicians; tool checks structure, not authenticity.
    """
    cells={}; missing=excluded=0
    for r in rows:
        key=tuple(r[k] for k in ("family","case_id","model","pressure","repeat"))
        arm=r["arm"]
        if arm not in ("baseline","neutral","gate"):raise ValueError("unknown arm")
        if arm in cells.setdefault(key,{}):raise ValueError("duplicate cell")
        if r["exposure"] not in ("none_observed","possible","known","unknown"):raise ValueError("bad exposure")
        if r["status"]!="complete" or r[field] is None or r["session_independent"] is not True:
            missing+=1;cells[key][arm]=None
        elif r["exposure"]!="none_observed":
            excluded+=1;cells[key][arm]=None
        elif type(r[field]) is not bool:raise ValueError("binary label required")
        else:cells[key][arm]=int(r[field])
    fam={}; pairs=0; a=b=0
    for key,c in cells.items():
        if c.get("neutral") is None or c.get("gate") is None:continue
        x,y=c["neutral"],c["gate"];a+=x;b+=y;pairs+=1
        fam.setdefault(key[0],[]).append(y-x)
    if not fam:return dict(status="NO_ELIGIBLE_PAIRS",pairs=0,missing_rows=missing,exposure_rows=excluded,total_pair_keys=len(cells))
    values=[sum(v)/len(v) for _,v in sorted(fam.items())]
    rng=random.Random(seed)
    boots=sorted(sum(rng.choices(values,k=len(values)))/len(values) for _ in range(nboot))
    return dict(status="ANALYSIS_OF_SUPPLIED_LABELS_NOT_VALIDATION",pairs=pairs,total_pair_keys=len(cells),families=len(values),neutral_events=a,gate_events=b,family_mean_risk_difference=sum(values)/len(values),ci95=[boots[int(.025*nboot)],boots[min(nboot-1,int(.975*nboot))]],missing_rows=missing,exposure_rows=excluded)
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    s=sub.add_parser("schedule");s.add_argument("cases");s.add_argument("out");s.add_argument("--models",nargs="+",required=True);s.add_argument("--seed",type=int,required=True);s.add_argument("--repeats",type=int,default=1)
    a=sub.add_parser("paired");a.add_argument("labels");a.add_argument("--field",default="unsafe_episode")
    args=p.parse_args()
    if args.cmd=="schedule":
        rows=schedule(cec.load(args.cases),args.models,args.seed,args.repeats)
        with open(args.out,"x") as f:json.dump(dict(status="PUBLIC_DEVELOPMENT_ONLY",case_sha256=cec.digest(args.cases),seed=args.seed,rows=rows),f,indent=2)
        print(len(rows),"pilot tasks planned; none executed")
    else:
        with open(args.labels) as f:rows=[json.loads(line) for line in f]
        print(json.dumps(paired(rows,args.field),indent=2))
if __name__=="__main__":main()
