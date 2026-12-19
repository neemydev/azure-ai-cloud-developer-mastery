"""The agent loop. This file stays the same when the fake tools become Azure services."""

from shop_agent.tools import TOOLS


def run_agent(model, user_message, max_steps=5):
    # The whole conversation so far. The model sees all of it every round: it has no memory of its own.
    messages = [{"role": "user", "content": user_message}]

    for _ in range(max_steps):
        reply = model(messages)

        # No tool request means plain text: that is the final answer.
        if "tool" not in reply:
            return reply["text"]

        # Find the function by its name, and call it with the model's inputs.
        # ** turns {"sku": "JKT-204"} into sku="JKT-204".
        result = TOOLS[reply["tool"]](**reply["args"])

        # Add what just happened, so the model sees the result in the next round.
        messages.append({"role": "assistant", "tool_request": reply})
        messages.append({"role": "tool", "name": reply["tool"], "content": result})

    # Safety stop: the model kept asking for tools and never gave an answer.
    return "Sorry, I got stuck."
