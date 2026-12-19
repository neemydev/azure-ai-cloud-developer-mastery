from shop_agent.agent import run_agent
from shop_agent.fake_model import make_fake_model
from shop_agent.tools import TICKETS


def test_plain_text_reply_is_returned_at_once():
    calls = []

    def model(messages):
        calls.append(messages)
        return {"text": "Hi! How can I help?"}

    assert run_agent(model, "Hello") == "Hi! How can I help?"
    assert len(calls) == 1  # one round: no tool ran


def test_broken_zip_chat_uses_three_tools_and_saves_a_ticket():
    model = make_fake_model([
        {"tool": "lookup_item", "args": {"sku": "JKT-204"}},
        {"tool": "search_knowledge_base", "args": {"query": "return policy"}},
        {"tool": "create_complaint_ticket", "args": {"order_id": "O-77", "problem": "broken zip"}},
        {"text": "Sorry about the zip. I opened ticket T-1001."},
    ])

    answer = run_agent(model, "My Summit jacket's zip broke after a week. Can I return it?")

    assert answer == "Sorry about the zip. I opened ticket T-1001."
    assert TICKETS == [{"id": "T-1001", "order_id": "O-77", "problem": "broken zip"}]


def test_the_model_sees_each_tool_result():
    seen = []
    replies = iter([
        {"tool": "lookup_item", "args": {"sku": "JKT-204"}},
        {"text": "It is the Summit Jacket."},
    ])

    def model(messages):
        seen.append(list(messages))  # a copy: what the model saw in THIS round
        return next(replies)

    run_agent(model, "What is JKT-204?")

    last = seen[1][-1]  # round 2: the newest message
    assert last["role"] == "tool"
    assert last["name"] == "lookup_item"
    assert last["content"]["name"] == "Summit Jacket"


def test_a_model_that_never_stops_gets_stuck_after_five_rounds():
    calls = []

    def model(messages):
        calls.append(messages)
        return {"tool": "lookup_item", "args": {"sku": "JKT-204"}}  # asks forever

    assert run_agent(model, "Hi") == "Sorry, I got stuck."
    assert len(calls) == 5


def test_max_steps_sets_the_limit():
    calls = []

    def model(messages):
        calls.append(messages)
        return {"tool": "lookup_item", "args": {"sku": "JKT-204"}}

    assert run_agent(model, "Hi", max_steps=2) == "Sorry, I got stuck."
    assert len(calls) == 2
