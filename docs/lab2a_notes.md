# Lab 2a notes — policy answers from Qdrant

Team: ____  ·  Model (`DUKKAN_MODEL`): `gemini-3.5-flash-lite`  ·  Embedding model: `intfloat/multilingual-e5-small` (384 dims)

## Ingestion (step 2)

| Item | Value |
| --- | --- |
| Chunks stored | 48 (6 files, heading strategy) |
| English / Arabic chunks | 24 / 24 |
| Time taken | 23.5 s (local Qdrant in Docker) |

## The six questions (step 6)

Paste the agent's reply and mark it. "Cited" means the source in square brackets matches a section that `search_policies` returned (check the trace).

| # | Question | Reply (short) | Correct? | Cited correctly? | Right language? |
| --- | --- | --- | --- | --- | --- |
| 1 | Can I return shoes I wore once? | Worn shoes can't be returned unless defective [returns.en.md §2.2] | Yes | Yes (top hit, 0.876) | Yes |
| 2 | هل الشحن مجاني للإسكندرية؟ | لا، الرسوم 45 جنيهًا لكل الطلبات [shipping.ar.md §3.2] | Yes | Yes (top hit, 0.875) | Yes |
| 3 | الضمان على الموبايل كام شهر؟ | 12 شهرًا من تاريخ الاستلام [warranty.ar.md §2.1] | Yes | Yes (top hit, 0.894) | Partly: answered in formal Arabic, not Egyptian dialect |
| 4 | 3ayez arga3 7aga kant sale | Items at 30%+ off are final sale unless defective [returns.ar.md §3]; offered a ticket | Yes | Yes, but weak match (0.809, just above the 0.80 threshold) | No: replied in Arabic script, and a stray Japanese word (チケット) slipped in |
| 5 | How long does a refund take to reach my card? | Card refunds take 7–10 business days after the item is checked [returns.en.md §6.2] | Yes | Yes (top hit, 0.898) | Yes |
| 6 | Do you sell iPhones in Saudi Arabia? | Dukkan only delivers inside Egypt [shipping.en.md §1] | n/a | Cited anyway: scores 0.80–0.82 passed the threshold, so it was not treated as "no result" | Yes |

## One thing that surprised us

The Franco-Arabic question was labelled "egyptian" and searched only the Arabic files with an English query, so every hit scored about 0.81, barely above the 0.80 threshold, and the reply came back in Arabic script instead of Franco. The out-of-scope iPhone question also cleared the threshold (0.816), which suggests 0.80 is too low for e5-small, whose unrelated scores sit around 0.75–0.82.
