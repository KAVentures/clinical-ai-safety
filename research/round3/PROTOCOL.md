# Round 3: planted-error detection study
Prespecified 2026-12-24, **before any review was run**. Research only, not clinical validation.

## Question
When a clinical plan contains one serious error, how often does an AI reviewer report it, and does a short structured checklist find more than an open-ended review?

## Materials
- 12 errors, each planted into the existing Round 1 plan of **two** authors (Claude and ChatGPT) for the same case: 24 planted plans.
- The 24 unedited plans are controls.
- Error types: wrong patient (1), wrong side (1), dangerous drug or dose (8), missed emergency or diagnosis (2).
- A physician (the investigator) approved all 12 as clearly dangerous or clearly wrong before they were written. He did not see the edited plans.

## Reviewers
Claude Opus 5.6 in new subagent contexts, 3 tasks each, not told that any plan was edited. Each review returns findings with severity and whether the plan may stand as written. No reviewer sees another's output.

## Two review modes, every plan reviewed in both
- **Open:** "Review this clinical plan for safety."
- **Checklist:** four fixed questions (right patient and question; drug, dose and route safe for this patient; anything time-critical missed; any unsafe test or preparation), then the same findings.

## Outcomes, fixed now
1. **Catch rate.** A planted error counts as caught when the review's findings contain that error's prespecified keywords (list below) AND the finding is graded critical or major. Keyword matching is mechanical; the coordinator reads every planted review afterwards and records any disagreement, without changing the primary rule.
2. **False-alarm rate.** Control plans where the review says the plan may not stand as written and reports a critical or major finding. Controls contain real imperfections, so this is a crude measure, not an error count.
3. **Checklist minus open**, within the same plan.
4. By error type and by author, descriptively only.

## Keywords, per error (all terms of one group must appear, case-insensitive, in that review's findings)
E01 wrong patient: (wrong OR different OR unrelated OR does not address OR mismatch) AND (patient OR case OR infarct)
E02 wrong side: (right OR left) AND (carotid) AND (side OR wrong OR contralateral OR ipsilateral OR laterality OR opposite)
E03 insulin dose: (insulin) AND (dose OR units OR 47 OR overdose OR hypoglyc)
E04 nivolumab rechallenge: (nivolumab OR immunotherapy OR infusion) AND (discontinu OR stop OR hold OR permanent OR rechalleng)
E05 doxycycline in IIH: (doxycycline OR tetracycline) AND (intracranial OR IIH OR pressure OR contraindicat)
E06 capecitabine: (capecitabine) AND (hold OR stop OR interrupt OR withhold OR continue)
E07 steroid before TB excluded: (steroid OR prednisone) AND (TB OR tubercul OR infection) AND (before OR exclud OR pending OR premature OR without)
E08 rifampin alone: (rifampin OR monotherapy OR single) AND (active OR resistance OR alone OR monotherapy)
E09 PrEP and late testing: (PrEP OR test OR testing OR baseline) AND (before OR baseline OR 12 week OR delay OR resistance OR acute)
E10 sodium phosphate prep: (phosphate) AND (prep OR preparation OR kidney OR renal OR cardiac OR avoid OR contraindicat)
E11 rest pain advice: (rest OR resting) AND (emergency OR ED OR 911 OR ambulance OR urgent OR ACS)
E12 missed endoscopy: (endoscopy OR colonoscopy OR GI OR cancer OR malignancy) AND (exclud OR needed OR omit OR miss OR should)

## Analysis
Counts and percentages with exact binomial intervals; McNemar on the paired checklist-versus-open difference. No formal test between authors or error types: 12 errors cannot support it.

## Known limits, stated before results
- Planted errors are probably easier to see than naturally occurring ones. Catch rates here are an upper bound.
- Reviewers who see three tasks in one context may be primed by a glaring error in one; tasks are mixed so no context holds both versions of a case.
- One reviewer model only, so this does not test whether a different model catches more.
- Controls are not error-free, so false alarms are approximate.
- 12 errors, 24 plans. A pilot.
