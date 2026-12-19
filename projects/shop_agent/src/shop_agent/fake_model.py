"""A pretend AI model for tests and the demo.

A "model" here is any function that takes the messages and returns ONE reply:
  {"text": "..."}                     a final answer, or
  {"tool": "<name>", "args": {...}}   a request to run a tool.

The fake model ignores the messages. It hands out the next reply from a script, one per call.
So it costs nothing, needs no internet, and gives the same result every time.
"""


def make_fake_model(script):
    replies = iter(script)  # walks through the script, one reply at a time

    def model(messages):
        return next(replies)

    return model
