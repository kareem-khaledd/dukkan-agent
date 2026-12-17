"""Lab 2c: Dukkan as a team — one coordinator and three specialists.

    dukkan_coordinator (no tools: it only routes)
      ├── order_agent       get_order_status                          read-only
      ├── returns_agent     search_policies, create_return_request    writes need confirmation
      └── complaints_agent  the Lab 2b plan-and-execute workflow      tickets need confirmation

The coordinator hands the conversation to one specialist with ADK's built-in
transfer_to_agent (ADK adds it automatically when an agent has sub_agents).
The coordinator reads each specialist's description to decide, so write
descriptions with examples, including Arabic and Franco-Arabic ones.

The specialists use SPECIALIST_MODEL if it is set in .env; the coordinator
uses DUKKAN_MODEL.
"""
from google.adk import Agent
from google.adk.tools import FunctionTool
from google.genai import types

from dukkan.config import get_model
from dukkan.tools import create_return_request, get_order_status, search_policies
from dukkan_complaints.agent import build_complaint_flow

LANGUAGE_RULE = "Reply in the customer's language style: English, Arabic, Egyptian dialect or Franco-Arabic."
HAND_BACK_RULE = "If the customer asks about something outside your job, transfer back to dukkan_coordinator."


# TODO (Lab 2c, step 1): give each specialist its tools and a three-line instruction
# that ends with LANGUAGE_RULE and HAND_BACK_RULE. Improve the descriptions too.
#   order_agent:      tools=[get_order_status]                       (read-only)
#   returns_agent:    tools=[search_policies,
#                            FunctionTool(create_return_request, require_confirmation=True)]
#   complaints_agent: tools=[build_complaint_flow(name="complaint_flow", model=...)]
#                     (the Lab 2b workflow, used as a tool: ADK can't hand a
#                     conversation to a Workflow directly, but an agent can call it)


def build_order_agent(model=None) -> Agent:
    return Agent(
        name="order_agent",
        model=model or get_model("SPECIALIST_MODEL"),
        description=(
            "Answers where an order is, when it will arrive (including orders running late) and what is in it. "
            'Examples: "Where is DK-10482?", "طلبي DK-10490 هيوصل امتى؟", "el order bta3i fein?"'
        ),
        instruction=f"""You answer questions about Dukkan orders: status, delivery dates, items and totals.
Always call get_order_status with the order ID (DK- and five digits); never guess. If it isn't found, ask the customer to check the number.
{LANGUAGE_RULE} {HAND_BACK_RULE}""",
        tools=[get_order_status],
    )


def build_returns_agent(model=None) -> Agent:
    return Agent(
        name="returns_agent",
        model=model or get_model("SPECIALIST_MODEL"),
        description=(
            "Handles returns, exchanges (wrong size or colour), refunds and the policy questions about them. "
            'Examples: "Can I return shoes I wore once?", "عايز أرجع الجاكيت", "3ayez arga3 el gazma"'
        ),
        instruction=f"""You handle Dukkan returns and exchanges, and answer return, refund, shipping and warranty policy questions.
Call search_policies first, answer only from its results and cite them as [doc section]; to record a return, call create_return_request (the customer confirms it).
{LANGUAGE_RULE} {HAND_BACK_RULE}""",
        tools=[search_policies, FunctionTool(create_return_request, require_confirmation=True)],
    )


def build_complaints_agent(model=None) -> Agent:
    return Agent(
        name="complaints_agent",
        model=model or get_model("SPECIALIST_MODEL"),
        description=(
            "Handles complaints that need several steps: damaged items, double charges, rude staff, angry customers. "
            'Examples: "I was charged twice for DK-10533", "الكرتون وصل مكسور والطلب اتأخر", "el mandoob kan 2alil el adab"'
        ),
        instruction=f"""You handle Dukkan complaints by calling complaint_flow once, with the customer's message and their language (for example "... language: egyptian").
complaint_flow plans the steps and carries them out; tickets wait for the customer's confirmation. Pass on its reply; never invent a ticket or a refund.
{LANGUAGE_RULE} {HAND_BACK_RULE}""",
        tools=[build_complaint_flow(name="complaint_flow", model=model)],
    )


# TODO (Lab 2c, step 2): write the coordinator's instruction. It must:
#   - read the message and transfer to exactly one specialist
#   - never answer order or policy questions itself ("you never answer; you only route")
#   - route by meaning in English, Arabic, Egyptian dialect and Franco-Arabic
#   - ask one clarifying question if it really can't tell (stretch task)
COORDINATOR_INSTRUCTION = """You are the front desk of Dukkan's customer support. You never answer; you only route.
Read the customer's message and transfer it to exactly one specialist with transfer_to_agent:
- order_agent: where an order is, when it arrives, what is in it, including "where is it? it's late".
- returns_agent: returning or exchanging an item, a wrong size or colour, refunds, and policy questions
  (returns, shipping, warranty), including "what can I do?" about an item they received.
- complaints_agent: problems that need a person: damaged items, double charges, rude staff, anger or threats.
A late order is an order question unless the customer also reports damage or a billing problem.
Route by meaning, whatever the language: English, Arabic, Egyptian dialect or Franco-Arabic
(for example "3ayez arga3 el gazma" is a return, "el order fein?" is an order question).
Never answer order or policy questions yourself, even if you know the answer.
If you really can't tell which specialist fits, ask one short clarifying question in the customer's language."""


def build_coordinator(model=None, specialist_model=None) -> Agent:
    return Agent(
        name="dukkan_coordinator",
        model=model or get_model(),
        description="Routes each Dukkan customer message to the order, returns or complaints specialist.",
        instruction=COORDINATOR_INSTRUCTION,
        sub_agents=[
            build_order_agent(specialist_model),
            build_returns_agent(specialist_model),
            build_complaints_agent(specialist_model),
        ],
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )


root_agent = build_coordinator()
