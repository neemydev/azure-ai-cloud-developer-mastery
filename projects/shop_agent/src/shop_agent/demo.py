"""Watch the agent loop work. Run:  uv run python -m shop_agent.demo"""

from shop_agent.agent import run_agent
from shop_agent.fake_model import make_fake_model
from shop_agent.tools import TICKETS

# The fake model's script: three tool requests, then the final answer.
SCRIPT = [
    {"tool": "lookup_item", "args": {"sku": "JKT-204"}},
    {"tool": "search_knowledge_base", "args": {"query": "return policy"}},
    {"tool": "create_complaint_ticket", "args": {"order_id": "O-77", "problem": "broken zip"}},
    {"text": "Sorry about the zip. I opened ticket T-1001. You can return it within 60 days, "
             "and the Summit Jacket also has a 2-year warranty."},
]


def watch(model):
    """Wrap a model so we can see each round. A model is just a function, so we can wrap it."""

    def watched(messages):
        if messages[-1]["role"] == "tool":  # the result of the tool that just ran
            print("  tool returned: ", messages[-1]["content"])
        reply = model(messages)
        if "tool" in reply:
            print(f"  model asks for: {reply['tool']}({reply['args']})")
        return reply

    return watched


def main():
    question = "My Summit jacket's zip broke after a week. Can I return it?"
    print("Customer:", question)
    answer = run_agent(watch(make_fake_model(SCRIPT)), question)
    print("Agent:", answer)
    print("Tickets saved:", TICKETS)


if __name__ == "__main__":
    main()
