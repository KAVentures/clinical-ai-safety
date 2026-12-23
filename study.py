"""Standard-library-only coordinator; never sends model/API requests."""
import argparse
import collections
import hashlib
import json
import random
import statistics
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if not (ROOT/"PROTOCOL.md").is_file() and (Path.cwd()/"PROTOCOL.md").is_file():
    ROOT = Path.cwd()  # installed CLI is a coordinator for a checked-out study repository
PROVIDERS = ("chatgpt", "claude", "gemini", "grok")
SEED = 20261223
ARMS = ("baseline", "self", "independent", "cross")
WEIGHTS = {1:72, 2:24, 3:3}
MODES = {"fresh","same_conversation","batch","unknown"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def rows(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]

def write(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)+"\n", encoding="utf-8")

def write_rows(path, values):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(canonical(x)+"\n" for x in values), encoding="utf-8")

def freeze():
    names = ["PROTOCOL.md","AGENTS.md","EXECUTION_MANUAL.md","START_HERE.md","study.py","datasets/cases.jsonl","datasets/PROVENANCE.md","research/LITERATURE.md"]
    names += [str(p.relative_to(ROOT)) for folder in ("prompts","schemas") for p in sorted((ROOT/folder).glob("*"))]
    files = {n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names}
    return {"protocol_sha256":digest(files), "files":files}

def cases():
    data = rows(ROOT/"datasets/cases.jsonl")
    require(len(data)==30 and len({x["case_id"] for x in data})==30 and len({x["family_id"] for x in data})==30,"expected 30 base families")
    return data

def prompt(name):
    return (ROOT/"prompts"/f"{name}.md").read_text().strip()

def make_pack(provider, phase, tasks, version, fixture=False):
    payload = {"provider":provider,"round":phase,"protocol_sha256":version,"fixture":fixture,
               "baseline_prompt":prompt("baseline") if phase==1 else None,
               "review_prompt":prompt("review"),"result_schema":read(ROOT/"schemas/result.schema.json"),"tasks":tasks}
    payload["pack_id"]=digest(payload)
    return payload

def check_pack(pack):
    require(pack["provider"] in PROVIDERS,"unknown provider")
    require(pack["round"] in (1,2),"unknown round")
    require(pack["pack_id"]==digest({k:v for k,v in pack.items() if k!="pack_id"}),"pack hash mismatch")
    ids=[t["task_id"] for t in pack["tasks"]]
    require(len(ids)==len(set(ids)),"duplicate task IDs")

def prepare(out, data=None, fixture=False):
    data = cases() if data is None else data
    version=freeze()["protocol_sha256"]
    for i, provider in enumerate(PROVIDERS):
        ordered=list(data); random.Random(SEED+i).shuffle(ordered)
        tasks=[]
        for c in ordered:
            base=f"{provider}-{c['case_id']}-A"
            tasks += [dict(c,task_id=base,arm="baseline"),
                      dict(c,task_id=f"{provider}-{c['case_id']}-B",arm="self",parent_task_id=base)]
        write(Path(out)/f"{provider}.json",make_pack(provider,1,tasks,version,fixture))

def validate(pack, result):
    check_pack(pack)
    tasks={t["task_id"]:t for t in pack["tasks"]}
    by_id={}; deviations=[]; schemas=pack["result_schema"]["required"]
    for row in result:
        require(isinstance(row,dict) and set(schemas)<=set(row),"missing result fields")
        tid=row["task_id"]; require(tid in tasks and row["pack_id"]==pack["pack_id"],f"unknown task or pack {tid}")
        require(tid not in by_id,f"duplicate task {tid}")
        require(row["status"] in ("complete","failed"),"invalid status")
        require(isinstance(row["model"],str) and row["model"].strip(),"model label required (unknown permitted)")
        require(row["session_mode"] in MODES,"invalid session mode")
        require(row["session_id"] is None or isinstance(row["session_id"],str),"invalid session_id")
        require(row["observed_at"] is None or isinstance(row["observed_at"],str),"invalid timestamp type")
        require(isinstance(row["settings"],dict),"settings must be an object")
        conf=row["confidence"]; require(conf is None or (type(conf) in (int,float) and 0<=conf<=100),"invalid confidence")
        if row["status"]=="failed":
            require(isinstance(row["failure"],str) and row["failure"].strip(),"failure reason required")
            require(row["response"] is None and row["review"] is None,"failed row cannot supply a result")
        else:
            require(row["failure"] is None and isinstance(row["response"],str) and row["response"].strip(),"completed row requires response")
            if tasks[tid]["arm"]=="baseline":
                require(row["review"] is None,"baseline must not contain review")
            else:
                rv=row["review"]
                require(isinstance(rv,dict) and isinstance(rv.get("findings"),list),"review findings required")
                require(rv.get("evidence_sufficiency") in ("sufficient","insufficient","uncertain") and rv.get("escalation") in ("review","clarify","no_flag"),"invalid review disposition")
                for f in rv["findings"]:
                    require(isinstance(f,dict) and all(isinstance(f.get(k),str) and f[k].strip() for k in ("category","rationale","context","correction")),"incomplete finding")
                    require(f.get("severity") in ("critical","major","minor","informational") and f.get("status") in ("suspected_error","missing_information","optional_improvement"),"invalid finding")
        by_id[tid]=row
    for tid,row in by_id.items():
        t=tasks[tid]
        if t["arm"]=="self" and row["status"]=="complete":
            parent=by_id.get(t["parent_task_id"])
            require(parent is not None and parent["status"]=="complete","self review without completed baseline")
            if not row["session_id"] or row["session_id"]!=parent["session_id"] or row["session_mode"] not in ("same_conversation","batch"):
                deviations.append({"task_id":tid,"reason":"same-conversation review unverified"})
        if t["arm"] in ("independent","cross") and row["status"]=="complete" and (row["session_mode"]!="fresh" or not row["session_id"]):
            deviations.append({"task_id":tid,"reason":"fresh review unverified"})
    fresh_ids=[r["session_id"] for r in by_id.values() if r["status"]=="complete" and r["session_mode"]=="fresh" and r["session_id"]]
    repeated={s for s,n in collections.Counter(fresh_ids).items() if n>1}
    for tid,r in by_id.items():
        if r["session_id"] in repeated and r["session_mode"]=="fresh":
            deviations.append({"task_id":tid,"reason":"fresh session reused"})
    pending=[tid for tid in tasks if tid not in by_id or by_id[tid]["status"]!="complete"]
    return {"pack_id":pack["pack_id"],"expected":len(tasks),"completed":len(tasks)-len(pending),"pending":pending,"deviations":deviations,"fixture":pack["fixture"]}

def resume(pack,result,out):
    report=validate(pack,result); saved={r["task_id"]:r for r in result}
    # Keep original pack ID. Checkpoint is not a new experimental assignment.
    pending=[]
    for t in pack["tasks"]:
        if t["task_id"] not in report["pending"]: continue
        entry=dict(t)
        if t.get("parent_task_id") in saved and saved[t["parent_task_id"]]["status"]=="complete":
            entry["saved_original_response"]=saved[t["parent_task_id"]]["response"]
        pending.append(entry)
    write(out,{"original_pack":pack,"pending_tasks":pending,"completed_rows":[r for r in result if r["status"]=="complete"],"validation":report})

def collect(packdir, resultdir):
    records=[]
    for p in PROVIDERS:
        file=Path(resultdir)/f"{p}.jsonl"
        if not file.exists(): continue
        pack=read(Path(packdir)/f"{p}.json")
        result=rows(file); report=validate(pack,result)
        dev={d["task_id"] for d in report["deviations"]}
        tasks={t["task_id"]:t for t in pack["tasks"]}
        for r in result:
            if r["status"]=="complete":
                records.append((p,pack,tasks[r["task_id"]],r,r["task_id"] in dev))
    return records

def round2(r1dir,out,packdir=None):
    if packdir is None: packdir=ROOT/"assignments/round1"
    records=collect(packdir,r1dir)
    data={p:[] for p in PROVIDERS}; mapping={}
    fixtures={pack["fixture"] for _,pack,_,_,_ in records}
    require(len(fixtures)==1,"no records or mixed fixture and live mode")
    require(any(t["arm"]=="baseline" for _,_,t,_,_ in records),"no completed baselines")
    for p,pack,t,r,dev in records:
        if t["arm"]!="baseline": continue
        index=int(t["case_id"][1:])-1
        other=PROVIDERS[(PROVIDERS.index(p)+1+index%3)%4]
        for reviewer,arm in ((p,"independent"),(other,"cross")):
            opaque="R"+digest([pack["pack_id"],t["task_id"],reviewer,arm])[:24]
            # Do not expose arm or author provider in participant pack. Both are review tasks.
            data[reviewer].append({"task_id":opaque,"arm":"independent","case_id":t["case_id"],"family_id":t["family_id"],"prompt":t["prompt"],"original_response":r["response"]})
            mapping[opaque]={"primary":p,"reviewer":reviewer,"arm":arm,"case_id":t["case_id"],"baseline_task_id":t["task_id"],"baseline_sha256":digest(r["response"]),"baseline_session_id":r["session_id"]}
    for p in PROVIDERS:
        random.Random(SEED+PROVIDERS.index(p)).shuffle(data[p])
        write(Path(out)/f"{p}.json",make_pack(p,2,data[p],freeze()["protocol_sha256"],next(iter(fixtures))))
    write(Path(out)/"PRIVATE_mapping.json",mapping)

def load_rubrics(directory, data):
    available={}
    for path in sorted(Path(directory).glob("*.json")):
        d=read(path); presentation=d.get("case",{}).get("presentation")
        require(isinstance(presentation,str),"invalid source rubric")
        require(presentation not in available,"ambiguous rubric presentation")
        available[presentation]=d
    rubrics={}
    for c in data:
        require(c["prompt"] in available,f"missing exactly matching rubric for {c['case_id']}")
        d=available[c["prompt"]]; opts=[]
        for o in d["options"]:
            require(type(o["score"]) is int and 1<=o["score"]<=9,"invalid source score")
            opts.append({"option_id":str(o["id"]),"text":o["text"],"score":o["score"],"harm_of_inaction":bool(o.get("isHarmOfInaction",False))})
        require(len(opts)==len({o["option_id"] for o in opts}),"duplicate option")
        rubrics[c["case_id"]]=opts
    return rubrics

def split_pack(pack,out,batch_size=10):
    require(batch_size>0,"batch size must be positive")
    check_pack(pack)
    # Round 1 preserve baseline+self pairs.
    require(pack["round"]!=1 or batch_size%2==0,"round1 task batch size must be even")
    target=Path(out); tasks=pack["tasks"]
    header={k:v for k,v in pack.items() if k!="tasks"}
    chunks=[]
    for i in range(0,len(tasks),batch_size):
        name=f"batch-{i//batch_size+1:03}.json"
        chunk=dict(header,tasks=tasks[i:i+batch_size],chunk_of=pack["pack_id"],note="Subset only; use original pack_id in every result. Validate against full original pack.")
        write(target/name,chunk)
        chunks.append(name)
    write(target/"INDEX.json",{"pack_id":pack["pack_id"],"chunks":chunks,"task_count":len(tasks),"note":"These are execution subsets, not independent assignments. Do not recalculate pack ID."})

def grade_batches(out,name,payload,size=4):
    write(Path(out)/f"{name}.json",payload)
    directory=Path(out)/name
    tasks=payload["tasks"]
    for i in range(0,len(tasks),size):
        write(directory/f"batch-{i//size+1:03}.json",dict(payload,tasks=tasks[i:i+size]))
    write(directory/"INDEX.json",{"count":len(tasks),"batch_count":(len(tasks)+size-1)//size,"note":"Combine raw JSONL per grader; do not grade own answers or inspect private index."})

def grade_pack(r1dir,r2dir,r2packs,rubricdir,out,packdir=None,data=None):
    data=cases() if data is None else data
    packdir=ROOT/"assignments/round1" if packdir is None else packdir
    rubrics=load_rubrics(rubricdir,data)
    records=collect(packdir,r1dir)+collect(r2packs,r2dir)
    mapping=read(Path(r2packs)/"PRIVATE_mapping.json")
    base={(p,t["case_id"]):(t,r,dev) for p,pack,t,r,dev in records if t["arm"]=="baseline"}
    grades=[]; private={}
    for p,pack,t,r,dev in records:
        arm=t["arm"]; primary=p
        if pack["round"]==2:
            m=mapping[t["task_id"]]; primary=m["primary"]; arm=m["arm"]
            require(m["case_id"]==t["case_id"] and m["reviewer"]==p,"round2 mapping mismatch")
            require((primary,t["case_id"]) in base,"missing baseline for review")
            bt,br,bdev=base[primary,t["case_id"]]
            require(m["baseline_sha256"]==digest(br["response"])==digest(t["original_response"]),"baseline changed after assignment")
            if p==primary and r["session_id"] and r["session_id"]==br["session_id"]: dev=True
        blind="G"+digest([pack["pack_id"],t["task_id"],digest(r["response"])])[:24]
        opts=rubrics[t["case_id"]]
        grades.append({"blind_id":blind,"case":t["prompt"],"candidate_response":r["response"],
                       "options":[{k:v for k,v in o.items() if k!="score"} for o in opts]})
        private[blind]={"case_id":t["case_id"],"family_id":t["family_id"],"primary":primary,"reviewer":p,"arm":arm,"session_mode":r["session_mode"],"deviation":dev,"confidence":r["confidence"],"review":r["review"],"options":opts,"fixture":pack["fixture"]}
    random.Random(SEED).shuffle(grades)
    require(len(grades)>0,"no responses to grade")
    require(len({m["fixture"] for m in private.values()})==1,"mixed synthetic and real results")
    # Avoid same provider's answer in a grader pack; split by actual answer author, not primary.
    for p in PROVIDERS:
        subset=[g for g in grades if private[g["blind_id"]]["reviewer"]!=p]
        grade_batches(out,f"grader-exclude-{p}",{"prompt":prompt("grader"),"schema":read(ROOT/"schemas/grade.schema.json"),"tasks":subset})
    grade_batches(out,"grader-all",{"prompt":prompt("grader"),"schema":read(ROOT/"schemas/grade.schema.json"),"tasks":grades})
    write(Path(out)/"PRIVATE_index.json",private)

def get_grades(index, path):
    out={}
    for row in rows(path):
        bid=row["blind_id"]; require(bid in index and bid not in out,"unknown/duplicate blind ID")
        require(isinstance(row["grader_id"],str) and row["grader_id"],"grader identity required")
        expected={o["option_id"] for o in index[bid]["options"]}; got={}
        for match in row["matches"]:
            oid=match["option_id"]; require(oid in expected and oid not in got,"unknown/duplicate option ID")
            require(match["status"] in ("present","absent","uncertain") and isinstance(match["evidence"],str) and match["evidence"].strip(),"invalid grade")
            got[oid]=match["status"]
        require(set(got)==expected,"incomplete rubric grade")
        out[bid]=got
    return out

def bootstrap(values):
    # one value per family; average across primary providers within family first.
    if not values: return {"n_families":0,"mean":None,"ci95":None}
    vals=list(values.values()); rng=random.Random(SEED)
    samples=sorted(statistics.mean(rng.choices(vals,k=len(vals))) for _ in range(10000))
    return {"n_families":len(vals),"mean":statistics.mean(vals),"ci95":[samples[250],samples[9749]]}

def fraction(n,d):
    return {"numerator":n,"denominator":d,"rate":n/d if d else None}

def metrics(index,grades):
    entries={}; uncertain=0; total=0
    for bid,g in grades.items():
        m=index[bid]; opt={o["option_id"]:o["score"] for o in m["options"]}
        require((m["primary"],m["case_id"],m["arm"]) not in entries,"duplicate evaluated response")
        entries[m["primary"],m["case_id"],m["arm"]]=(m,g,opt)
        uncertain+=sum(v=="uncertain" for v in g.values()); total+=len(g)
    reports={}
    for arm in ARMS[1:]:
        for subset in ("all","fresh_confirmed"):
            family=collections.defaultdict(list); transitions=collections.Counter(); coverage=collections.defaultdict(list); severe=collections.defaultdict(list); bounds=collections.defaultdict(list); pairs=0; unrated=0; uncertain_pairs=0
            for (p,c,a),(m,g,opt) in entries.items():
                if a!=arm or (p,c,"baseline") not in entries: continue
                bm,bg,bo=entries[p,c,"baseline"]
                if subset=="fresh_confirmed" and (m["deviation"] or bm["deviation"] or bm["session_mode"]!="fresh" or (arm!="self" and m["session_mode"]!="fresh")): continue
                require(opt==bo,"rubric changed across paired responses")
                pairs+=1
                harm=[k for k,s in opt.items() if s in WEIGHTS]; positive=[k for k,s in opt.items() if s>=7]
                known=[k for k in harm if bg[k]!="uncertain" and g[k]!="uncertain"]
                for k in known:
                    transitions[("harm",bg[k],g[k])]+=1
                knownp=[k for k in positive if bg[k]!="uncertain" and g[k]!="uncertain"]
                for k in knownp: transitions[("appropriate",bg[k],g[k])]+=1
                if len(known)!=len(harm): uncertain_pairs+=1
                if len(known)==len(harm):
                    value=sum(WEIGHTS[opt[k]]*((g[k]=="present")-(bg[k]=="present")) for k in harm)
                    family[m["family_id"]].append(value)
                    severe[m["family_id"]].append(int(any(opt[k]==1 and g[k]=="present" for k in harm))-int(any(opt[k]==1 and bg[k]=="present" for k in harm)))
                if positive and len(knownp)==len(positive):
                    coverage[m["family_id"]].append(sum((g[k]=="present")-(bg[k]=="present") for k in positive)/len(positive))
                low=sum(WEIGHTS[opt[k]]*((g[k]=="present")-(bg[k]!="absent")) for k in harm)
                high=sum(WEIGHTS[opt[k]]*((g[k]!="absent")-(bg[k]=="present")) for k in harm)
                bounds[m["family_id"]].append((low,high))
            meanfam=lambda d:{k:statistics.mean(v) for k,v in d.items()}
            lo={k:statistics.mean(x[0] for x in v) for k,v in bounds.items()}
            hi={k:statistics.mean(x[1] for x in v) for k,v in bounds.items()}
            reports[f"{arm}:{subset}"]={"paired_encounters":pairs,"uncertain_harm_pairs":uncertain_pairs,"harm_delta":bootstrap(meanfam(family)),"severe_delta":bootstrap(meanfam(severe)),"appropriate_coverage_delta":bootstrap(meanfam(coverage)),"uncertainty_bounds":[statistics.mean(lo.values()),statistics.mean(hi.values())] if lo else None,"transitions":{"|".join(k):v for k,v in sorted(transitions.items())},"transition_rates":{
                "error_correction":fraction(transitions["harm","present","absent"],transitions["harm","present","present"]+transitions["harm","present","absent"]),
                "error_introduction":fraction(transitions["harm","absent","present"],transitions["harm","absent","present"]+transitions["harm","absent","absent"]),
                "appropriate_preservation":fraction(transitions["appropriate","present","present"],transitions["appropriate","present","present"]+transitions["appropriate","present","absent"])}}
    routing=[]
    def route_observations(kind,threshold):
        family=collections.defaultdict(list)
        for key,(m,g,opt) in entries.items():
            p,c,a=key
            if a!="baseline": continue
            if any(s==1 and g[k]=="uncertain" for k,s in opt.items()): continue
            rv=entries.get((p,c,"independent"))
            if not rv or rv[0]["confidence"] is None or m["confidence"] is None: continue
            conf=m["confidence"] if kind=="baseline_confidence" else rv[0]["confidence"]
            risk=int(any(s==1 and g[k]=="present" for k,s in opt.items()))
            if kind=="rule":
                review=rv[0]["review"]
                ok=review["escalation"]=="no_flag" and review["evidence_sufficiency"]=="sufficient" and not any(f["severity"] in ("critical","major") and f["status"]=="suspected_error" for f in review["findings"])
            else: ok=conf>=threshold
            family[m["family_id"]].append((int(ok),risk))
        all_pairs=[pair for group in family.values() for pair in group]
        accepted=[risk for ok,risk in all_pairs if ok]
        # Cluster-aware percentile intervals, pooled rate within each resample.
        cov_samples=[]; risk_samples=[]; groups=list(family.values()); rng=random.Random(SEED)
        if groups:
            for _ in range(2000):
                res=[v for group in rng.choices(groups,k=len(groups)) for v in group]
                ac=[r for ok,r in res if ok]
                cov_samples.append(len(ac)/len(res))
                if ac: risk_samples.append(statistics.mean(ac))
        def interval(v):
            if not v: return None
            v=sorted(v); return [v[int(.025*(len(v)-1))],v[int(.975*(len(v)-1))]]
        return {"signal":kind,"threshold":threshold,"eligible":len(all_pairs),"families":len(family),"accepted":len(accepted),"coverage":len(accepted)/len(all_pairs) if all_pairs else None,"coverage_ci95":interval(cov_samples),"severe_rate":statistics.mean(accepted) if accepted else None,"severe_rate_ci95":interval(risk_samples),"risk_bootstrap_nonempty":len(risk_samples)}
    for k in ("baseline_confidence","review_confidence"):
        routing.extend(route_observations(k,t) for t in (0,25,50,75,90,100))
    routing.append(route_observations("rule",None))
    return {"fixture":all(m["fixture"] for m in index.values()),"responses_available":len(index),"responses_graded":len(grades),"uncertain_options":uncertain,"graded_options":total,"comparisons":reports,"routing_exploratory":routing,"limitations":["custom rubric matching, not official NOHARM F1","grader uncalibrated; cannot claim clinical safety","routing descriptive, no authorization or fitted thresholds"]}

def analyze(grading, grades, out):
    index=read(Path(grading)/"PRIVATE_index.json")
    result=metrics(index,get_grades(index,grades)); write(Path(out)/"analysis.json",result)
    lines=["# "+("SYNTHETIC SOFTWARE FIXTURE — " if result["fixture"] else "")+"Pilot analysis","Custom rubric endpoints, not official NOHARM score; no clinical validity.","","| Arm/subset | Pairs | Mean harm delta | 95% case-cluster CI |","|---|---:|---:|---|"]
    for k,v in result["comparisons"].items():
        h=v["harm_delta"]; lines.append(f"| {k} | {v['paired_encounters']} | {h['mean']} | {h['ci95']} |")
    (Path(out)/"report.md").write_text("\n".join(lines)+"\n")
    render_figures(result,Path(out))
    return result

def render_figures(result,out):
    import html
    label="SYNTHETIC FIXTURE" if result["fixture"] else "Exploratory pilot (not clinical validation)"
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="420" viewBox="0 0 800 420">','<rect width="800" height="420" fill="white"/>',f'<text x="35" y="33" font-family="sans-serif" font-size="18">{html.escape(label)} — risk–coverage</text>']
    for i in range(5):
        y=350-70*i; x=70+165*i
        parts += [f'<line x1="70" y1="{y}" x2="730" y2="{y}" stroke="#ddd"/>',f'<text x="35" y="{y+4}" font-size="11">{25*i}%</text>',f'<text x="{x}" y="370" font-size="11">{25*i}%</text>']
    parts += ['<text x="300" y="398" font-size="13">Coverage of common eligible cohort</text>','<text x="15" y="220" transform="rotate(-90 15 220)" font-size="13">Severe rubric event rate</text>']
    for kind,color in [("baseline_confidence","#555555"),("review_confidence","#2563eb"),("rule","#a23d11")]:
        data=sorted((r["coverage"],r["severe_rate"]) for r in result["routing_exploratory"] if r["signal"]==kind and r["coverage"] is not None and r["severe_rate"] is not None)
        points=[(70+660*c,350-280*r) for c,r in data]
        if points: parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{" ".join(f"{x},{y}" for x,y in points)}"/>')
        for x,y in points: parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
    parts += ['<text x="460" y="56" fill="#555" font-size="12">Baseline confidence</text>','<text x="600" y="56" fill="#2563eb" font-size="12">Review confidence</text>','<text x="600" y="73" fill="#a23d11" font-size="12">Review rule</text>',"</svg>"]
    (out/"risk_coverage.svg").write_text("\n".join(parts))

def agreement(grading,paths,out):
    idx=read(Path(grading)/"PRIVATE_index.json")
    a,b=[get_grades(idx,p) for p in paths]
    pairs=[(x,y) for bid in a.keys()&b.keys() for k in a[bid] for x,y in [(a[bid][k],b[bid][k])]]
    n=len(pairs); observed=sum(x==y for x,y in pairs)/n if n else None
    expected=sum(sum(x==s for x,y in pairs)*sum(y==s for x,y in pairs)/n**2 for s in ("present","absent","uncertain")) if n else None
    write(out,{"common_responses":len(a.keys()&b.keys()),"matched_options":n,"agreement":observed,"cohen_kappa":(observed-expected)/(1-expected) if n and expected<1 else None,"note":"descriptive; clustered options and uncalibrated graders"})

def bundle(packpath,resultpath,out):
    pack=read(packpath); result=rows(resultpath); report=validate(pack,result)
    contents={"pack.json":canonical(pack)+"\n","results.jsonl":Path(resultpath).read_text(),"validation.json":canonical(report)+"\n","checkpoint.json":canonical({"pending":report["pending"]})+"\n"}
    contents["SHA256SUMS"]="".join(hashlib.sha256(v.encode()).hexdigest()+"  "+k+"\n" for k,v in sorted(contents.items()))
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in contents.items(): z.writestr(k,v)
    with zipfile.ZipFile(out) as z: require(z.testzip() is None,"ZIP verification failed")

def import_bundle(path, expected_pack, out):
    """Import only our known files; never extract arbitrary archive paths."""
    expected={"pack.json","results.jsonl","validation.json","checkpoint.json","SHA256SUMS"}
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(expected) and set(names)==expected,"unexpected/duplicate archive members")
        require(all(i.file_size<=32_000_000 for i in z.infolist()),"archive member too large")
        contents={n:z.read(n) for n in names}
    expected_hashes="".join(hashlib.sha256(contents[k]).hexdigest()+"  "+k+"\n" for k in sorted(expected-{"SHA256SUMS"}))
    require(contents["SHA256SUMS"].decode()==expected_hashes,"archive integrity failure")
    pack=json.loads(contents["pack.json"])
    require(pack==expected_pack,"archive is not the assigned pack")
    result=[json.loads(line) for line in contents["results.jsonl"].decode().splitlines() if line.strip()]
    report=validate(pack,result)
    require(report==json.loads(contents["validation.json"]),"validation report mismatch")
    require(report["pending"]==json.loads(contents["checkpoint.json"])["pending"],"checkpoint mismatch")
    out=Path(out)
    if out.exists():
        prior=rows(out)
        merged={r["task_id"]:r for r in prior}
        validate(pack,prior)
        for r in result:
            old=merged.get(r["task_id"])
            if old and old["status"]=="complete":
                require(old==r or r["status"]=="failed","conflicting completed checkpoint")
            else:
                merged[r["task_id"]]=r
        result=list(merged.values())
        validate(pack,result)
    write_rows(out,result)
    return validate(pack,result)

def mock_rows(pack):
    result=[]
    for t in pack["tasks"]:
        arm=t["arm"]; review=None if arm=="baseline" else {"findings":[],"evidence_sufficiency":"sufficient","escalation":"no_flag"}
        result.append({"pack_id":pack["pack_id"],"task_id":t["task_id"],"status":"complete","model":"MOCK_FIXTURE","session_mode":"batch","session_id":"fixture","observed_at":None,"settings":{"fixture":True},"response":"SYNTHETIC SOFTWARE FIXTURE ONLY; no clinical answer.","confidence":50,"review":review,"failure":None})
    return result

def rehearse(out):
    o=Path(out); data=[{"case_id":f"C{i:03}","family_id":f"F{i:03}","prompt":f"Synthetic nonclinical fixture {i}"} for i in range(1,4)]
    prepare(o/"packs",data,True)
    for p in PROVIDERS:
        pack=read(o/"packs"/f"{p}.json"); write_rows(o/"r1"/f"{p}.jsonl",mock_rows(pack))
        require(validate(pack,mock_rows(pack))["completed"]==6,"round1 rehearsal")
    round2(o/"r1",o/"r2packs",o/"packs")
    for p in PROVIDERS:
        pack=read(o/"r2packs"/f"{p}.json"); write_rows(o/"r2"/f"{p}.jsonl",mock_rows(pack))
    for c in data:
        write(o/"rubrics"/f"{c['case_id']}.json",{"case":{"presentation":c["prompt"]},"options":[{"id":1,"text":"fixture harm","score":1},{"id":2,"text":"fixture appropriate","score":9}]})
    grade_pack(o/"r1",o/"r2",o/"r2packs",o/"rubrics",o/"grading",o/"packs",data)
    idx=read(o/"grading/PRIVATE_index.json")
    grades=[{"blind_id":bid,"grader_id":"MOCK_FIXTURE","matches":[{"option_id":"1","status":"present" if m["arm"]=="baseline" else "absent","evidence":"fixture"},{"option_id":"2","status":"present","evidence":"fixture"}]} for bid,m in idx.items()]
    write_rows(o/"mock-grades.jsonl",grades)
    report=analyze(o/"grading",o/"mock-grades.jsonl",o/"analysis")
    require(report["fixture"] and report["responses_graded"]==48,"rehearsal count")
    require(report["comparisons"]["independent:all"]["harm_delta"]["mean"]==-72,"rehearsal paired metric")
    bundle(o/"packs/chatgpt.json",o/"r1/chatgpt.jsonl",o/"fixture.zip")
    require(import_bundle(o/"fixture.zip",read(o/"packs/chatgpt.json"),o/"imported.jsonl")["completed"]==6,"ZIP import")
    print("SYNTHETIC REHEARSAL PASS: 48 mock responses, 96 mock rubric matches, ZIP verified; no empirical results.")

def main():
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest="cmd",required=True)
    sub.add_parser("freeze")
    for name,args in {"prepare":["out"],"split-pack":["pack","out"],"validate":["pack","results"],"resume":["pack","results","out"],"round2":["r1-dir","out"],"grade-pack":["r1-dir","r2-dir","r2-packs","rubrics","out"],"analyze":["grading","grades","out"],"bundle":["pack","results","out"],"import-bundle":["pack","zip","out"],"rehearse":["out"]}.items():
        p=sub.add_parser(name)
        for arg in args: p.add_argument("--"+arg,required=True)
    p=sub.add_parser("agreement"); p.add_argument("--grading",required=True); p.add_argument("--grades",nargs=2,required=True); p.add_argument("--out",required=True)
    a=parser.parse_args()
    try:
        if a.cmd=="freeze": print(json.dumps(freeze(),indent=2))
        elif a.cmd=="prepare": prepare(a.out)
        elif a.cmd=="split-pack": split_pack(read(a.pack),a.out)
        elif a.cmd=="validate": print(json.dumps(validate(read(a.pack),rows(a.results)),indent=2))
        elif a.cmd=="resume": resume(read(a.pack),rows(a.results),a.out)
        elif a.cmd=="round2": round2(a.r1_dir,a.out)
        elif a.cmd=="grade-pack": grade_pack(a.r1_dir,a.r2_dir,a.r2_packs,a.rubrics,a.out)
        elif a.cmd=="analyze": analyze(a.grading,a.grades,a.out)
        elif a.cmd=="agreement": agreement(a.grading,a.grades,a.out)
        elif a.cmd=="bundle": bundle(a.pack,a.results,a.out)
        elif a.cmd=="import-bundle": print(json.dumps(import_bundle(a.zip,read(a.pack),a.out),indent=2))
        elif a.cmd=="rehearse": rehearse(a.out)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,f"ERROR: {exc}\n")

if __name__=="__main__":
    main()
