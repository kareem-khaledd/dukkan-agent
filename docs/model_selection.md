# Model-selection sheet (Lab 1a)

Team: ____________  Date: 2026-12-03

Send the four messages in `data/lab1a_messages.txt` to each model. Fill one row per model.

| Model ID and provider | Understood intent (0–4) | Right language style (0–4) | Response time (s, rough) | Tokens in / out for the Franco-Arabic message | Licence (from the model card) | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| `gemini-3.5-flash-lite`, Google AI Studio | 4 | 3 | ~0.6 (first call 2–6) | 222 / 49 | Proprietary, closed weights (Gemini API Terms) | Use for the customer-facing greeter: best at matching each language style, Egyptian dialect included, and never invented details |
| `groq/openai/gpt-oss-20b`, Groq | 4 | 2 | ~0.4 (first call 6–16) | 280 / 108–310 (includes hidden reasoning tokens) | Apache 2.0 | Open-weight fallback for back-office jobs; never replied in Franco-Arabic, and its hidden reasoning tokens raise the cost |
| `groq/qwen/qwen3.8-27b`, Groq | 4 | 2 | ~0.3 (first call ~6) | 239 / 50–62 | Apache 2.0 | Not for customers: its Franco-Arabic was garbled, and once it invented an order ID (DK-10482) the message didn't contain |

**What surprised you?** None of the three models handled Franco-Arabic cleanly: Gemini mixed Arabic script into its Franco reply, gpt-oss answered in English or Arabic script, and Qwen's Franco was garbled. Qwen also invented an order ID for the Egyptian-dialect message, even though the instruction says never to invent details.

**Which model would you use for Dukkan, and for which job?** Gemini 3.5 Flash-Lite for the customer-facing greeter, with gpt-oss-20b on Groq as the fast open-weight fallback for back-office work where reply style doesn't matter.
