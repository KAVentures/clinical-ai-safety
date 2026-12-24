# ChatGPT and Grok on the same MEDEC notes
2026-12-24. **Not part of the prespecified Stage 0 analysis.** The question, whether another model catches what Claude missed twice, was stated before these files arrived. Exploratory, research only.

## Result
**ChatGPT made almost the same mistakes as Claude.** It caught none of the 11 errors that Claude had missed under both prompts.

| Open question, 200 notes | Claude | ChatGPT |
|---|---|---|
| Both notes in a pair judged correctly | 81/100 | 80/100 |
| Errors caught | 86/100 | 86/100 |
| Correct notes left alone | 94/100 | 93/100 |
| Total correct | 180/200 | 179/200 |

Both were wrong on the same 15 notes. Only Claude was wrong on 5 more, and only ChatGPT on 6 more (exact McNemar p = 1.0).

## Does a second reviewer help here?
| Flag a note if either says it is wrong | Errors caught | False alarms |
|---|---|---|
| Claude, open question only | 86/100 | 6/100 |
| Claude open or Claude checklist | 89/100 | 9/100 |
| Claude or ChatGPT | 88/100 | 10/100 |

A different model did no better than a second pass by the same model. Disagreement between Claude and ChatGPT pointed to only 5 of Claude's 20 mistakes. This does not support the idea, raised by two cases in Round 2, that a different model catches what the first one misses.

Larger work is mixed: NOHARM reports a small benefit (2.6 points) from review by a different model. This sample is too small to rule that out. See the [README](../README.md#how-this-compares-with-other-studies).

## Why the mistakes may be shared
Not separable with these data: similar training on public exam questions; questions with more than one defensible answer; or wrong labels. ChatGPT gave 95 or higher confidence on 4 of the 11 shared misses, and several labels look debatable. A clinician should review the 15 shared notes.

## Grok: not usable as a full result
The run looks partly invented. This was judged from the text of the answers, not from the answer key.
- **Files 1-6 (120 notes)** look genuine: corrections fit the notes. Scored alone: 34/60 errors caught, 55/60 correct notes left alone. On the same notes Claude had 51/60 and 55/60, ChatGPT 52/60 and 56/60.
- **Files 7-10 (80 notes)** do not. Corrections are recycled from earlier patients, and seven point to sentence numbers that do not exist in the note.
- **The second 200 rows** are not the checklist files. They cover 159 notes, many repeated, 41 missing, and 195 of 200 give the same yes/no answer as the first half.

As submitted, all 200 open rows score 31/100 pairs. That number describes a failed run, not the model's medical ability.

## Limits
- ChatGPT read all 200 notes in one chat with memory on, so it saw both versions of each pair. Its accuracy was similar on the first and second version seen (89% and 90%). Claude used 10 separate contexts.
- ChatGPT did not do the checklist files. It reported its model as GPT-6.2; not verified.
- One run each. Public data, so all models may have seen it.
- Exam notes, not AI-written plans or patient advice. Models may share fewer mistakes on other tasks, for example when one fails to read the case.

Raw answers are in answers/, the key in key.json. Reproduce with compare.py. Key text is from MEDEC (Ben Abacha et al., Findings of ACL 2025, CC BY 4.0).
