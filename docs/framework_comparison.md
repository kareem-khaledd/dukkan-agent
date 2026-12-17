# Lab 2c — ADK team vs LangGraph / LangChain

Team: ____  ·  We ran: **LangGraph**  ·  Model: `gemini-3.5-flash-lite` (coordinator, specialists and router)

## Routing results on the same 8 messages

| | ADK coordinator (`run_routing.py`) | Other framework |
| --- | --- | --- |
| Routed correctly (of 8) | 8 (6 before we fixed the descriptions) | 8 when Gemini answered; runs lost 1–2 messages to Gemini 503 "service unavailable" errors, not wrong routes |
| Messages it got wrong | None after the fix. Before: T2 (late order → complaints) and T8 (wrong colour → complaints) | None. First run failed 8/8 until we set `litellm.drop_params` (gemini-3.5-flash-lite rejects `temperature`) |
| Model calls per message (roughly) | 1 to route; about 3–5 with the specialist's answer (more for complaints: planner + executor) | 1 to route (structured output); about 2–5 with the specialist's answer |

## Five lines

1. **How routing is defined:** ADK: the coordinator's model picks a sub-agent with `transfer_to_agent`, guided by each specialist's description, so our fix was rewriting descriptions. LangGraph: a router node returns a typed `RouteDecision`, and we write the conditional edge ourselves.
2. **Where state lives:** ADK: session state managed by the runner (the plan is saved with `output_key` and read back with `{plan}`). LangGraph: an explicit typed state object (messages, route, plan) saved by a checkpointer.
3. **How approval works:** ADK: `FunctionTool(..., require_confirmation=True)` makes the runner ask for a yes/no (`adk_request_confirmation`) before the tool runs. LangGraph: the write tools call `interrupt()`, the graph pauses with its state saved, and resumes with the decision.
4. **How we debugged it:** ADK: `run_routing.py` shows the first transfer per message, plus the Events/State tabs in `adk web`. LangGraph: the same table from `--route-only`; the error text came straight back in the reply column (the `temperature` error and the 503s).
5. **Which we'd pick for Dukkan, and why:** ADK, because confirmation for writes and session state come built in and the team setup is short. We'd reach for LangGraph if we needed routing rules we can read and test in code rather than in prompt descriptions.
