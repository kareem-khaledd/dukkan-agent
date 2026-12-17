"""Lab 2b: a plan-and-execute workflow for complaints that need several steps.

    customer message -> planner -> executor -> reply
                         |            |
              writes a numbered    follows the plan with the real tools;
              plan to state["plan"] create_ticket waits for the customer's "yes"

The planner has no tools: it only writes the plan. The executor reads the plan
from session state (a {plan} placeholder in its instruction) and carries it out.
The step limit (ADK_MAX_LLM_CALLS) applies to the whole run.

Lab 2c reuses build_complaint_flow() as the complaints specialist.
"""
from google.adk import Agent, Workflow
from google.adk.tools import FunctionTool
from google.genai import types

from dukkan.config import get_model
from dukkan.tools import create_ticket, get_order_status, search_policies

# The planner's reply is saved in session state under this key (output_key below).
# In an instruction, "{plan}" is replaced with that saved value.
PLAN_KEY = "plan"

PLANNER_INSTRUCTION = """You plan how Dukkan's support team handles a customer complaint.
Dukkan is an Egyptian online store. Do not answer the customer and do not call any tools.

First decide the customer's language style from their message alone: english, arabic, egyptian,
franco or mixed. An English message is english, so its search and reply are in English.

Write a numbered plan of at most 5 steps. Each step uses one of these tools, or is the final reply:
- get_order_status(order_id): looks up an order's status, dates, items and total. Use it first
  whenever the customer gives an order ID (DK- and five digits).
- search_policies(query, language): searches the returns, shipping and warranty policies.
  Write the query in the same language as the customer's message (Arabic words for an Arabic or
  Egyptian message, English words for an English one), since only that language's files are searched. language is the customer's: english, arabic,
  egyptian, franco or mixed. Skip this step when no policy can apply, for example a double charge.
- create_ticket(summary, priority, order_id): opens a ticket for a person on the team. Use it for
  refunds, cancellations, damaged items, billing problems and anything the tools can't solve.
  Calling it shows the customer a yes/no confirmation, so never plan a separate step to ask
  whether they want a ticket. priority is low, normal or high.

No other tools exist. Never plan a step with any other tool. Agents can't issue refunds, cancel
orders or change records: plan a ticket for those instead.

Check the facts before acting: look up the order before searching policies or opening a ticket.
The last step is always a reply to the customer in their language style (English, Arabic,
Egyptian dialect or Franco-Arabic). Write only the plan, nothing else.

Example, for "DK-10482 arrived broken":
1. get_order_status(order_id="DK-10482") to confirm the order and its items.
2. search_policies(query="item arrived damaged", language="english") for the damaged-item rule.
3. create_ticket(summary="DK-10482 arrived damaged", priority="high", order_id="DK-10482").
4. Reply in English: apologise, cite the policy, and say the ticket is waiting for their confirmation.

Write the plan itself in English, whatever the customer's language; only the search query and
the final reply follow the customer's language. Never write a step that says a ticket "has been
opened", and never a step that asks the customer to confirm the ticket: create_ticket does that."""

EXECUTOR_INSTRUCTION = """You are Dukkan's support agent.

Follow this plan:

{plan}

Rules:
- Carry out the plan step by step, in order, using only the tools it names.
- If a tool returns an error (for example the order is not found), stop there and tell the
  customer politely what went wrong. Do not continue with the later steps.
- Answer policy questions only from search_policies results, and cite each policy fact as
  [doc section], for example [returns.en.md §2.3].
- When the plan reaches create_ticket, say in one line what the ticket will contain, then call
  create_ticket in the same turn. The system asks the customer to confirm it: never ask "do you
  want a ticket?" in text instead of calling the tool.
- Never say a ticket was opened or give a ticket number unless create_ticket returned one.
- You can't issue refunds, cancel orders or change records yourself.
- After the last step, stop, and reply in the customer's language style: English, Arabic,
  Egyptian dialect or Franco-Arabic. Keep the reply short."""


def build_planner(model=None) -> Agent:
    return Agent(
        name="planner",
        model=model or get_model(),
        description="Writes a numbered plan for a complaint using only the real tools.",
        instruction=PLANNER_INSTRUCTION,
        output_key=PLAN_KEY,  # saves the plan to session state
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )


def build_executor(model=None) -> Agent:
    return Agent(
        name="executor",
        model=model or get_model(),
        description="Carries out the complaint plan with the order, policy and ticket tools.",
        instruction=EXECUTOR_INSTRUCTION,
        tools=[
            get_order_status,
            search_policies,
            FunctionTool(create_ticket, require_confirmation=True),
        ],
    )


def build_complaint_flow(name: str = "dukkan_complaints", model=None, reflection: bool | None = None) -> Workflow:
    """Planner then executor, connected in an ADK Workflow.

    Stretch task: add a reviewer agent after the executor that checks the reply
    against the plan and the customer's language, and revises it at most once.
    """
    planner = build_planner(model)
    executor = build_executor(model)
    return Workflow(
        name=name,
        description="Handles complaints that need several steps: plans first, then acts with the real tools.",
        edges=[("START", planner, executor)],
    )


root_agent = build_complaint_flow()
