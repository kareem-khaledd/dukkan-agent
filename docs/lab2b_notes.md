# Lab 2b notes — plan-and-execute complaints

Team: ____  ·  Model: `gemini-3.5-flash-lite`

For each complaint, copy the plan from session state (ADK web: the **State** tab, key `plan`) and note what the executor did (the **Trace** / **Events** tab).

| # | Complaint | Plan (short) | Did the executor follow it? | Ticket only after "yes"? |
| --- | --- | --- | --- | --- |
| 1 | DK-10517 is late and the box arrived damaged | 1. get_order_status · 2. search_policies (english) · 3. create_ticket (high) · 4. Reply in English | Yes, all steps in order; cited [returns.en.md §2.3] | Yes: confirmation requested, 0 tickets before yes |
| 2 | طلبت مقاس غلط في DK-10490 وعايز أبدله | 1. get_order_status · 2. search_policies("استبدال مقاس", egyptian) · 3. create_ticket (normal) · 4. Reply in Egyptian | Yes, after the fix (before it, it skipped create_ticket) | Yes: confirmation requested, 0 tickets before yes |
| 3 | I was charged twice for DK-10533 | 1. get_order_status · 2. create_ticket (high) · 3. Reply in English (no policy search: none applies) | Yes | Yes: confirmation requested, 0 tickets before yes |

## The bad plan we fixed (step 5)

- What was wrong (an invented tool? a skipped check? too many steps?): every plan put create_ticket at step 3 but ended with "ask the customer to confirm opening the ticket". The executor skipped create_ticket and asked in plain text, so ADK's real confirmation never appeared. Once it even told an Egyptian customer "تم فتح تيكت" (a ticket was opened) when none existed. The planner also wrote an English search query ("exchange wrong size") for an Arabic message, so the Arabic-only search found nothing.
- What we changed in the planner's instruction: said that calling create_ticket itself shows the customer a yes/no confirmation, so no step may ask for it or say a ticket "has been opened"; the plan is written in English, but the search query and the reply follow the customer's language; skip search_policies when no policy applies (a double charge). The executor now must call create_ticket when the plan reaches it, and never claim a ticket without an ID.
- The plan after the change (complaint 2): 1. get_order_status(order_id="DK-10490") · 2. search_policies(query="استبدال مقاس", language="egyptian") · 3. create_ticket(summary="DK-10490 size exchange request", priority="normal", order_id="DK-10490") · 4. Reply in Egyptian Arabic: explain the exchange policy and that the ticket is waiting for their confirmation.
