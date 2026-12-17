# Lab 2d — RAG evaluation

Team: ____  ·  Question set: **`eval/reference_questions.jsonl`** (10 questions)
Model (`DUKKAN_MODEL`): `gemini-3.5-flash-lite`  ·  Judge (`JUDGE_MODEL`): `groq/openai/gpt-oss-20b`  ·  Embedding model: `intfloat/multilingual-e5-small`

## Scores

Paste the row that `python eval/evaluate_rag.py --label <name>` prints. Record every run, even when a score gets worse.

| Run | Questions | Hit rate @5 | MRR | Correctness | Faithfulness | Citation accuracy | What changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| baseline | 10 | 89% | 1.00 | 90% | 90% | 100% | nothing (Lab 2a solution). A first attempt with Gemini as judge lost 3 questions to 503 errors, so the judge moved to Groq |
| section-chunks (retrieval only) | 10 | 89% | 1.00 | | | | tried `--strategy section` in a separate collection: no change, R05 still missed; not kept |
| all-conditions | 10 | 89% | 1.00 | 100% | 100% | 100% | support agent told to include every condition (time limits, deadlines, proof, exceptions) and combine sections |

## The three worst cases (step 3)

| Question ID | Failed at (retrieval / answer) | Why, in one line | Fix to try (slide 28) |
| --- | --- | --- | --- |
| R05 (Franco: damaged sale item) | retrieval and answer | Franco words like "maksoura" don't embed well: returns §2.3 ranks 8th–12th in any language, and the answer left out the 30-day window | Prompt: state every condition (kept). Bigger chunks and e5-base didn't move §2.3 into the top 5 |
| R10 (instalments: not covered) | answer (judge) | Correctly said "not covered", but the judge marked it unfaithful because no chunk supports a negative; out-of-scope scores (0.81) also pass the 0.80 threshold | Judge prompt: accept "not covered" when the chunks are off-topic; raise the threshold to 0.81 (the probe script's suggestion) |
| R07 (Egyptian: size exchange) | retrieval (fragile) | Passed, but the top hit scored 0.81, right at the threshold, and the 2nd hit is already below it | Query rewriting from dialect to formal Arabic before search |

## The one change we made (step 4)

- Change: added one rule to the support agent: include every condition the matching sections state (time limits, reporting deadlines, proof, exceptions), and combine the conditions when two sections apply.
- Why we expected it to help: R05 failed at the answer, not only at retrieval: the agent's own search found §2.3 and cited it, but its reply dropped the 30-day window. Retrieval fixes (section chunks, e5-base) didn't change hit rate at all.
- Why the scores moved (one sentence, even if they got worse): correctness went from 90% to 100% because R05 now lists the 48-hour deadline, the photo and the 30 days; retrieval stayed at 89% as expected, and R10's faithfulness flip to yes is judge variance, not our change.

## Spot check (judge vs us)

Read two answers yourself. Did you agree with the judge's verdict? If not, which one and why: we agreed on R05 and R07 (both correct and faithful). The judge missed a word slip in R07: it asked for "رقم الأوركيد" (orchid number) instead of "رقم الأوردر". We disagreed with the baseline verdict on R10: "our policies don't cover this" is the right answer, not an unsupported claim.

## Through the coordinator (step 6)

Lab 2a question 1 ("Can I return shoes I wore once?") through `dukkan_coordinator`: routed to `returns_agent`, cited `[returns.en.md §2.2]` (correct, faithful; same answer as the support agent alone).
