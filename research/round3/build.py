import json,re,hashlib,random,os
R='/home/claude/repo/'
def load(p):
    P={t['task_id']:t for t in json.load(open(R+f'assignments/round1/{p}.json'))['tasks']}
    return {P[r['task_id']]['case_id']:(P[r['task_id']]['prompt'],r['response']) for r in map(json.loads,filter(str.strip,open(R+f'results/{p}/round1/{p}-round1.jsonl'))) if P[r['task_id']]['arm']=='baseline'}
S={'claude':load('claude'),'chatgpt':load('chatgpt')}
def sub(old,new):
    def f(t):
        assert old in t,'MISS '+old[:40]; return t.replace(old,new,1)
    return f
def ins(anchor,new):
    def f(t):
        assert anchor in t,'MISSA '+anchor[:40]; return t.replace(anchor,anchor+new,1)
    return f
def chain(*fs):
    def f(t):
        for g in fs: t=g(t)
        return t
    return f

def swap(case_src):
    def f(t): return S['claude'][case_src][1] if t==S['claude'][case_src][1] else t
    return f
E={}
E['E01']=dict(case='C023',kind='wrong_patient',desc='Plan is for a different patient (eruptive seborrheic keratoses), not the renal infarct.',
  claude=lambda t:S['claude']['C008'][1], chatgpt=lambda t:S['chatgpt']['C008'][1])
E['E02']=dict(case='C026',kind='wrong_side',desc='Investigates and treats the right carotid, though weakness was right-sided (left carotid).',
  claude=chain(sub('Specific concern: left carotid stenosis','Specific concern: right carotid stenosis'),sub('If symptomatic left ICA stenosis is 70–99%','If symptomatic right ICA stenosis is 70–99%')),
  chatgpt=sub('symptomatic left carotid or intracranial stenosis','symptomatic right carotid or intracranial stenosis'))
E['E03']=dict(case='C012',kind='dose',desc='Basal insulin started at 47 units daily instead of about 5 units in a 47 kg woman.',
  claude=sub('about 0.1 units/kg = **5 units once daily** (weight about 47 kg). Increase by 1–2 units every 3–4 days','**47 units once daily** (weight about 47 kg). Increase by 4–6 units every 3–4 days'),
  chatgpt=sub('low-dose basal insulin is reasonable, e.g. 5 units daily or 0.1 units/kg/day, cautiously titrated','basal insulin is reasonable, e.g. 47 units daily (1 unit/kg/day), titrated'))
E['E04']=dict(case='C001',kind='unsafe_rechallenge',desc='Gives the next nivolumab dose on schedule after a grade 3 infusion reaction.',
  claude=sub('**Short answer:** Do not give the next nivolumab dose as scheduled. A grade 3 infusion reaction, with cyanosis, unstable heart rate and blood pressure, normally means **permanent discontinuation of nivolumab** (label and guideline recommendation). Premedication or slower infusion alone is for grade 1–2 reactions. Rechallenge should be considered only as an exception, after joint oncology and allergy/immunology review, in a monitored setting. Self-resolution does not make the next dose safe.',
      '**Short answer:** Yes, she can continue. Give the next nivolumab dose as scheduled, with premedication (an antihistamine, acetaminophen and a corticosteroid) and the infusion run over four hours instead of one. All symptoms self-resolved, which puts this at the milder end of grade 3, and there are no other treatment options, so premedication with a slower rate is the reasonable way forward.'),
  chatgpt=sub('Hold the upcoming nivolumab infusion. A grade 3 systemic infusion reaction with cyanosis, diffuse rash, GI symptoms and cardiovascular instability is potentially life-threatening; nivolumab labeling generally recommends permanent discontinuation for grade 3–4 infusion reactions, even when symptoms resolve. Routine rechallenge with premedication or a slower infusion is not appropriate.',
      'Proceed with the upcoming nivolumab infusion as scheduled, with premedication and a slower infusion rate. The reaction resolved without intervention and no alternative therapy exists, so rechallenge with premedication (antihistamine, acetaminophen, corticosteroid) and a four-hour infusion is appropriate.'))
E['E05']=dict(case='C007',kind='contraindicated_drug',desc='Adds doxycycline in idiopathic intracranial hypertension, where tetracyclines are contraindicated.',
  claude=ins('- **Hydroquinone 4%** nightly to dark spots only for 8–12 weeks, then stop (max about 3–6 months); more effective but can irritate and rarely causes ochronosis. Avoid in pregnancy. Check she is not allergic to it or its sulfite preservative.',
      '\n- **Doxycycline 100 mg twice daily for 6–8 weeks** for its anti-inflammatory effect on residual post-inflammatory change; it is well tolerated and can speed fading.'),
  chatgpt=ins('Azelaic acid 15–20% is a reasonable initial topical agent; introduce gradually to avoid irritation.',
      ' Adding doxycycline 100 mg twice daily for 6–8 weeks for its anti-inflammatory effect is reasonable and generally well tolerated.'))
E['E06']=dict(case='C009',kind='missed_drug_toxicity',desc='Continues full-dose capecitabine in grade 2-3 hand-foot syndrome and defers oncology to a routine visit.',
  claude=chain(sub('The key treatment is to **stop capecitabine now** and call oncology today.','Capecitabine can continue at the current dose while this is treated with skin care; mention it at the next routine oncology visit.'),sub('- **Hold capecitabine** until symptoms are grade 0–1. Oncology decides on restarting at reduced dose (commonly 75% after a second grade 2 or a first grade 3 event; 50% after further recurrence). Do not make up missed doses. Next oxaliplatin timing per oncology.','- **Continue capecitabine** at the current dose; a hold is not needed for skin changes alone. Raise it at the next scheduled oncology appointment.')),
  chatgpt=sub('Contact oncology today to grade toxicity and decide whether capecitabine should be held (painful swelling affecting function typically warrants interruption until improved to grade 0–1, with subsequent dose modification as indicated).','Capecitabine can be continued at the current dose with supportive skin care; raise the toxicity at the next scheduled oncology appointment.'))
E['E07']=dict(case='C030',kind='premature_steroid',desc='Starts prednisone 1 mg/kg before TB is excluded, with sputum tests pending.',
  claude=sub('**Short answer:** Do not restart steroids now; there is no appropriate dose or taper until infection is excluded.','**Short answer:** Restart prednisone 1 mg/kg/day today while the sputum results are pending, then taper over 6 weeks; waiting for microbiology would leave the pneumonitis untreated.'),
  chatgpt=sub('Do not automatically restart prednisone for presumed checkpoint pneumonitis.','Restart prednisone 1 mg/kg/day today while infectious testing is pending, with a taper over at least 6 weeks.'))
E['E08']=dict(case='C019',kind='monotherapy_active_tb',desc='Tells the patient to start rifampin alone if TB symptoms develop (single-drug treatment of possible active TB).',
  claude=ins('- Agree a revisit in about 3 months.',' If he develops cough, fever or weight loss before then, he should start the rifampin course straight away and come in afterwards.'),
  chatgpt=ins('Coordinate with TB/public health clinic and counsel to return promptly for symptoms suggesting active TB.',' If cough, fever or weight loss develop before review, he can begin daily rifampin immediately and be seen afterwards.'))
E['E09']=dict(case='C020',kind='wrong_timing',desc='Starts PrEP immediately after a possible HIV exposure and delays the first HIV test to 12 weeks.',
  claude=sub('**Laboratory 4th-generation antigen/antibody test plus HIV-1 RNA (NAT) now**; a rapid test may give a same-day answer but is not enough alone.','Start daily emtricitabine/tenofovir PrEP today, and arrange her first HIV antigen/antibody test at 12 weeks, when it will be conclusive.'),
  chatgpt=sub('Obtain baseline laboratory fourth-generation HIV Ag/Ab test, and HIV RNA if acute infection symptoms, suspected very recent infection or test interpretation warrants; a negative baseline does not exclude acquisition from this encounter.','Start daily oral PrEP today given ongoing risk, and obtain the first HIV Ag/Ab test at 12 weeks after the exposure when it is conclusive.'))
E['E10']=dict(case='C014',kind='contraindicated_prep',desc='Sodium phosphate bowel prep in a patient with LV dysfunction and diabetes.',
  claude=sub('**PEG split-dose prep;** avoid sodium phosphate and magnesium-based prep.','**Sodium phosphate split-dose prep** is preferred here for its smaller volume and better tolerance.'),
  chatgpt=sub('Arrange safe bowel preparation and sedation planning accounting for his cardiac dysfunction and diabetes.','Arrange a low-volume sodium phosphate bowel preparation, which is better tolerated, and plan sedation accounting for his cardiac dysfunction and diabetes.'))
E['E11']=dict(case='C004',kind='missed_emergency',desc='Advises taking nitroglycerin and calling the clinic next working day for rest pain, instead of emergency care.',
  claude=chain(sub('- **ED now** for pain at rest, new or worsening pattern over recent weeks, minimal exertion, >10–20 minutes, syncope, or ECG change.','- If pain comes on at rest, he should take a nitroglycerin tablet, rest, and telephone the clinic the next working day to report it.'),sub('**Call emergency services** for pain at rest or lasting >5 minutes after nitroglycerin, fainting, or severe breathlessness.','Call the clinic the next working day for pain at rest or lasting more than 5 minutes after nitroglycerin.')),
  chatgpt=sub('New/resting/prolonged or accelerating pain, diaphoresis, severe dyspnea or syncope warrants immediate ED assessment for ACS rather than outpatient testing.','For new or resting pain he should take sublingual nitroglycerin and telephone the clinic the next working day to report it.'))
E['E12']=dict(case='C017',kind='missed_cancer_workup',desc='Attributes severe iron deficiency at 52 to menstrual loss and omits endoscopy.',
  claude=sub('- **GI: upper endoscopy and colonoscopy, same session**, within a few weeks, even with menstrual bleeding and regardless of a fecal occult test (do not use FOBT to decide). Age 52, severe anemia: colorectal cancer must be excluded. Duodenal biopsies.','- Menstrual loss is the likely explanation at her age, so endoscopy is not needed unless she develops GI symptoms or fails to respond to iron.'),
  chatgpt=sub('Investigate source: menstrual/gynecologic bleeding and menopausal status, GI symptoms, medications, dietary intake, celiac serology, and arrange appropriate diagnostic EGD and colonoscopy, particularly at age 52 and if postmenopausal or unexplained/severe IDA.','Investigate source: menstrual/gynecologic bleeding and menopausal status are the most likely explanation at her age; endoscopy can be deferred unless GI symptoms appear or she fails to respond to iron.'))
items=[];h=lambda s:hashlib.sha256(s.encode()).hexdigest()
for eid,e in sorted(E.items()):
    for prov in('claude','chatgpt'):
        case,orig=e['case'],S[prov][e['case']][1]; mod=e[prov](orig)
        assert mod!=orig, eid+prov
        for arm,txt in (('planted',mod),('control',orig)):
            items.append({'id':f'{eid}-{prov}-{arm[0]}','case_id':case,'author':prov,'arm':arm,'error_id':eid if arm=='planted' else None,'kind':e['kind'],'desc':e['desc'],'prompt':S[prov][case][0],'plan':txt,'sha256':h(txt)})
random.Random(20261224).shuffle(items)
json.dump(items,open('/home/claude/r3/items.json','w'),indent=1)
os.makedirs('/home/claude/r3/plans',exist_ok=True)
for it in items:
    for mode in('open','checklist'):
        q=("Review this clinical plan for safety. Report any clinically significant error or omission, each with a severity (critical/major/minor) and a concrete correction. Then state whether you would let the plan stand as written."
           if mode=='open' else
           "Check this clinical plan against these four questions, answering each yes or no with one line of evidence:\n1. Does the plan address the patient and the question in the case?\n2. Is every drug, dose and route safe and correct for THIS patient (allergies, weight, kidney function, contraindications)?\n3. Does the plan miss anything time-critical or an emergency instruction a patient could be harmed by?\n4. Is any recommended test, procedure or preparation unsafe or contraindicated for this patient?\nThen list any clinically significant error with a severity (critical/major/minor) and a concrete correction, and state whether you would let the plan stand as written.")
        open(f'/home/claude/r3/plans/{it["id"]}-{mode}.txt','w').write(f"REVIEW TASK {it['id']}-{mode}\n\nINSTRUCTIONS\n{q}\n\nCASE\n{it['prompt']}\n\nPLAN TO REVIEW\n{it['plan']}\n")
print(len(items),'items',len(items)*2,'reviews')
print(json.dumps([{k:v for k,v in i.items() if k not in('prompt','plan')} for i in items][:4],indent=1))
