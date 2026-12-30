# 02 — The agent skeleton

**Section:** 2 of 26 · **Project:** shop_agent · **Date:** 2026-12-19

## In one sentence

An **agent** is a small loop. An AI model asks to use a **tool** (a plain Python function), our program runs
it, we give the answer back to the model, and we repeat until the model has a final reply for the customer.

## Why it matters

Without this idea, three things go wrong:

- **The model guesses.** Ask a model "What is Pine & Peak's return policy?" and it has never heard of the shop.
  It makes something up. With a tool, it looks the answer up first.
- **One question needs many steps.** "My zip broke, can I return it?" needs the product, the policy and a
  ticket. One call to the model is not enough. We need a loop.
- **You wait for Azure for nothing.** If the first version needed a real database and a real model, you could
  not start until Azure was ready, and every test would cost money. With **fakes** (pretend versions that keep
  data in a Python list), we start today, for free.

## How it works

### 1. Who does what

This is the most important thing in the lesson:

> **The model never runs anything. It only asks. Our program does the work.**

The model is like a customer service person who cannot touch the computer. They say "please look up
JKT-204". You (our program) look it up and read the result back to them. Then they decide what to do next.

### 2. The loop

```text
Customer: "My Summit jacket's zip broke after a week. Can I return it?"
   │
   ▼
┌─────────────────────── the loop ────────────────────────┐
│ 1. Send all messages so far to the MODEL.               │
│ 2. The model answers with ONE of two things:            │
│      a) plain text       → that is the final answer. STOP.   │
│      b) "please call X"  → we run tool X, add the result    │
│                            to the messages, go back to 1.   │
└─────────────────────────────────────────────────────────┘
   │
   ▼
Agent: "Sorry about the zip. I opened ticket T-1001. ..."
```

For the zip question, the loop goes round **three times** and ends on the fourth:

| Round | The model says | We do | Result |
|---|---|---|---|
| 1 | "call `lookup_item` with `JKT-204`" | find the product in a dictionary | Summit Jacket, 2-year warranty |
| 2 | "call `search_knowledge_base` with `return policy`" | find matching FAQ lines | "Returns within 60 days" |
| 3 | "call `create_complaint_ticket` for order O-77, broken zip" | save a ticket in a list | `T-1001` |
| 4 | plain text | nothing, we return the text | the final answer |

### 3. The five tools

Each tool is a **plain Python function**. Today they are all fake. Each later section swaps one fake for a
real Azure service.

| Tool | Today (fake) | Becomes real in |
|---|---|---|
| `search_knowledge_base` | looks for a word in a Python list | section 6 (PostgreSQL + pgvector) |
| `search_catalogue` | looks for a word in product names | section 9 (Cosmos DB vector search) |
| `lookup_item` | reads a Python dictionary by SKU | section 8 (Cosmos DB point read) |
| `add_lead` | adds to a Python list | sections 11 and 13 (Service Bus queue + Function) |
| `create_complaint_ticket` | adds to a Python list | sections 11 to 13 (Service Bus topic, Function, Event Grid) |

A **SKU** is a product code, like `JKT-204`.

### 4. Two rules that make the swap easy

1. **A tool keeps the same name, the same inputs and the same kind of output.** Only the inside changes.
   `lookup_item("JKT-204")` today reads a dictionary. In section 8 it reads Cosmos DB. The agent loop never
   notices, because it only calls `lookup_item(sku)`.
2. **The model is a function too.** It takes the messages and returns a reply. So we can plug in a **fake
   model** that just plays back a script. A test with a fake model gives the **same result every time**, costs
   nothing and needs no internet. Later we plug in a real model, and the loop stays the same.

### 5. What a real model needs that the fake does not

A real model cannot see our Python functions. For each tool we must also give it a short description: the
name, what it does, and what inputs it takes. That is how the model decides which tool to ask for. Model
providers call this "tool use" or "function calling". The fake model skips this, because its script already
knows what to ask for.

One more difference: some real models can ask for **several tools in one reply**. Our small loop runs one tool per
round, which is enough to learn the idea.

## In code

This is the whole idea in about 70 lines. Today it is only a lesson script. It is not part of the project yet,
because we have no spec. We write the real version after you approve a spec and a plan.

**Part 1: the five fake tools.**

```python
FAQ = [
    ("return", "Returns are accepted within 60 days of delivery."),
    ("ship", "Standard shipping takes 3 to 5 working days."),
    ("warrant", "Jackets and boots have a 2-year warranty."),
]
PRODUCTS = {
    "JKT-204": {"name": "Summit Jacket", "price": 189, "warranty_years": 2},
    "TNT-101": {"name": "Ridge 2-Person Tent", "price": 249, "warranty_years": 1},
    "BTS-330": {"name": "Trail Boots", "price": 139, "warranty_years": 2},
}
LEADS = []
TICKETS = []

def search_knowledge_base(query):
    return [text for word, text in FAQ if word in query.lower()]

def search_catalogue(query):
    words = query.lower().split()
    return [p for p in PRODUCTS.values() if any(w in p["name"].lower() for w in words)]

def lookup_item(sku):
    return PRODUCTS.get(sku)

def add_lead(name, interest):
    LEADS.append({"name": name, "interest": interest})
    return "Lead saved."

def create_complaint_ticket(order_id, problem):
    ticket_id = f"T-{1000 + len(TICKETS) + 1}"
    TICKETS.append({"id": ticket_id, "order_id": order_id, "problem": problem})
    return ticket_id

TOOLS = {
    "search_knowledge_base": search_knowledge_base,
    "search_catalogue": search_catalogue,
    "lookup_item": lookup_item,
    "add_lead": add_lead,
    "create_complaint_ticket": create_complaint_ticket,
}
```

- `FAQ` and `PRODUCTS` are our pretend database. They are plain Python data.
- `search_knowledge_base` keeps every FAQ line whose keyword appears in the question. This is a **stand-in**.
  Searching by *meaning* is what sections 4 to 6 teach.
- `PRODUCTS.get(sku)` returns the product, or `None` if the SKU does not exist.
- `TOOLS` is a dictionary from a tool's **name** to its **function**. The loop uses it to find the right
  function when the model says a name.

**Part 2: the loop.**

```python
def run_agent(model, user_message, max_steps=5):
    messages = [{"role": "user", "content": user_message}]
    for _ in range(max_steps):
        reply = model(messages)
        if "tool" not in reply:
            return reply["text"]

        result = TOOLS[reply["tool"]](**reply["args"])

        messages.append({"role": "assistant", "tool_request": reply})
        messages.append({"role": "tool", "name": reply["tool"], "content": result})
    return "Sorry, I got stuck."
```

- `messages` is the whole conversation so far. The model sees all of it every round. It has no memory of its own.
- `reply = model(messages)`: ask the model what to do next.
- `if "tool" not in reply`: no tool request means plain text, so this is the final answer. Return it.
- `TOOLS[reply["tool"]](**reply["args"])`: find the function by name, and call it with the inputs the model gave.
  `**` turns `{"sku": "JKT-204"}` into `sku="JKT-204"`.
- The two `append` lines add what just happened (the request, then the result) to the conversation. That is
  how the model learns the result in the next round.
- `max_steps=5` is a safety stop. If the model keeps asking for tools forever, the loop ends after 5 rounds.

**Part 3: a fake model.**

```python
def make_fake_model(script):
    replies = iter(script)
    return lambda messages: next(replies)

script = [
    {"tool": "lookup_item", "args": {"sku": "JKT-204"}},
    {"tool": "search_knowledge_base", "args": {"query": "return policy"}},
    {"tool": "create_complaint_ticket", "args": {"order_id": "O-77", "problem": "broken zip"}},
    {"text": "Sorry about the zip. I opened ticket T-1001. You can return it within 60 days, "
             "and the Summit Jacket also has a 2-year warranty."},
]
```

- The fake model ignores the messages. It just hands out the next reply from the script, one per round.
- The script is exactly the four rounds from the table above.

**What it prints** (I ran it):

```text
Customer: My Summit jacket's zip broke after a week. Can I return it?
  model asks for: lookup_item({'sku': 'JKT-204'})
  tool returned:  {'name': 'Summit Jacket', 'price': 189, 'warranty_years': 2}
  model asks for: search_knowledge_base({'query': 'return policy'})
  tool returned:  ['Returns are accepted within 60 days of delivery.']
  model asks for: create_complaint_ticket({'order_id': 'O-77', 'problem': 'broken zip'})
  tool returned:  T-1001
Agent: Sorry about the zip. I opened ticket T-1001. You can return it within 60 days, and the Summit Jacket also has a 2-year warranty.
Tickets saved: [{'id': 'T-1001', 'order_id': 'O-77', 'problem': 'broken zip'}]
```

**What the demo leaves out on purpose** (we add it only if something breaks):
- If the model asks for a tool that does not exist, or gives wrong inputs, the demo crashes.
- A real tool can fail (the database is down). The demo does not catch that.
- Real code would also keep a log of every round.

## On the exam

**Honest answer: the exam does not test agent code.** The study guide has no bullet about agent loops. The
time goes to the Azure services. So this section is not about exam facts. It is about **building the thing
that the exam services plug into**.

But it does prepare you for the exam style, "which service would you pick?". Look at the table of five tools.
Each one picks a different service for a reason:

| Need | Service we pick | Why |
|---|---|---|
| Find FAQ text by meaning | PostgreSQL + pgvector | A relational database that can also search vectors |
| Find products by meaning, with lots of JSON items | Cosmos DB vector search | A document database that scales and can also search vectors |
| Get **one** product when you know its SKU | Cosmos DB point read | Reading one item by its ID and partition key is the cheapest, fastest read |
| Save a lead, and one worker handles each lead | Service Bus **queue** | One message goes to one consumer |
| Save a ticket, and many parties want a copy | Service Bus **topic** | One message goes to many subscriptions |

You will meet each of these again in its own section.

## Cost and local version

| Thing | Cost |
|---|---|
| Everything in this section | **0** |

It all runs on your Mac (or Windows laptop) in plain Python. There is no Azure, no Docker and no internet.
It does not need your Azure subscription at all.

## Connects to

- **Before:** [lesson 1](01-azure-basics.md) was about Azure itself. This section does not use Azure yet.
  The idea from lesson 1 that matters later: when the tools become real, they sign in with
  `DefaultAzureCredential`.
- **Next, section 3:** the big picture of how Azure is built, with diagrams. Ideas only, no code.
- **Then section 4:** embeddings and search by meaning, done by hand in plain Python. It is the first step
  towards replacing the keyword search in `search_knowledge_base`.
- **Sections 6, 8, 9, 11 to 13:** each swaps one fake tool for a real service. The loop does not change.
  A section's tests keep using the fakes.

## Try it yourself

1. Copy the three code parts into one file, for example `agent_demo.py` on your Desktop, and run it with
   `python3 agent_demo.py`. Check that you get the output above.
2. Change the **script**. Make the fake model call `add_lead` for a hiking club that wants 20 tents. Then print
   `LEADS` at the end and check that the lead is saved.
3. Break it on purpose. Make the fake model ask for a tool called `refund_money`. Read the error. Then write
   down, in one sentence, what the loop should do instead of crashing.

**The spec this leads to:** `/new-spec shop_agent fake-tools`. It writes the intent for the real version in
`projects/shop_agent/`: the loop, the five fake tools, and tests that use a fake model. That first intent also
decides which real model we use later. The tests do not need a real model, so we can decide that calmly.

## Check yourself

1. In the loop, who actually runs `lookup_item`: the model or our program?
2. Why do we test with a **fake model** instead of a real one?
3. In section 8, `lookup_item` changes from a dictionary to Cosmos DB. What must stay the same, so that the
   loop does not have to change?

<details><summary>Answers</summary>

1. **Our program.** The model only asks, by giving a tool name and inputs. The loop looks up the function
   in `TOOLS` and calls it.
2. A fake model gives the **same answer every time**, costs **nothing**, and needs **no internet or Azure**.
   So the tests are fast, free and never fail by chance. A real model's answers change from run to run.
3. The tool's **name**, its **inputs** (`sku`) and the **kind of result** (a product, or `None`). Only the
   inside of the function changes.

</details>

## Official sources

**Checked:** 2026-12-30, against the Microsoft pages below.

### Read next to this lesson

The official AI-200 course has **no module** about agent loops, because the exam does not test them.
The closest official page is
[How to use function calling](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/function-calling). It shows the same idea with a real
model: the model asks, your program runs the function, and you send the result back.

### Docs used for the facts

- The model only asks, our program runs the tool: [Function calling](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/function-calling)
- Point read: [Optimize request cost in Azure Cosmos DB](https://learn.microsoft.com/en-us/azure/cosmos-db/optimize-cost-reads-writes)
- Queue or topic: [Service Bus queues, topics, and subscriptions](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-queues-topics-subscriptions)

The agent loop, the five tools and the shop data are **our own example**. They do not come from Microsoft.
