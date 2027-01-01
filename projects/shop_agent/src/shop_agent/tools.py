"""The agent's five tools. Today they are all FAKES: the data lives in Python.

Each later section swaps the inside of ONE function for a real Azure service.
The name, the inputs and the kind of result never change, so agent.py never changes.
"""

from shop_agent.fake_embeddings import fake_embed
from shop_agent.vectors import vector_search

# Our pretend database. Each FAQ line is one chunk.
FAQ = [
    "Returns are accepted within 60 days of delivery.",
    "Refunds go back to your card within 5 working days.",
    "Standard shipping takes 3 to 5 working days.",
    "Shipping is free on orders over $100.",
    "Jackets and boots have a 2-year warranty.",
    "We repair broken zips for free during the warranty.",
]
# "Indexing": embed every chunk ONCE, when the program starts. Becomes a PostgreSQL table in section 6.
# For each FAQ line, build a pair: (the text, its 4 numbers). The [ ] collects the pairs in a list.
# Example of one pair: ("Shipping is free on orders over $100.", [0.0, 0.6, 0.0, 0.8])
KB = [(chunk, fake_embed(chunk)) for chunk in FAQ]

# A dictionary: the SKU (product code) leads to the details of that product.
PRODUCTS = {
    "JKT-204": {"name": "Summit Jacket", "price": 189, "warranty_years": 2},
    "TNT-101": {"name": "Ridge 2-Person Tent", "price": 249, "warranty_years": 1},
    "BTS-330": {"name": "Trail Boots", "price": 139, "warranty_years": 2},
}
LEADS = []    # becomes a Service Bus queue in section 11
TICKETS = []  # becomes a Service Bus topic in section 11


def search_knowledge_base(query):
    """The 2 FAQ lines closest in MEANING to the question. Real version: PostgreSQL + pgvector (section 6)."""
    # Read it from the inside out:
    # 1. fake_embed(query)       turns the question into 4 numbers
    # 2. vector_search(..., KB)  compares them with every FAQ line, gives the best 2 as (score, text)
    # 3. [text for score, text]  keeps the text and drops the score
    return [text for score, text in vector_search(fake_embed(query), KB)]


def search_catalogue(query):
    """Products whose name contains any word of the query. Real version: Cosmos DB vector search (section 9)."""
    # Make it small letters, then cut it at the spaces: "Warm Jacket" -> ["warm", "jacket"]
    words = query.lower().split()
    # Go through every product p. Keep it if any() word is found inside its name.
    return [p for p in PRODUCTS.values() if any(w in p["name"].lower() for w in words)]


def lookup_item(sku):
    """One product by its SKU, or None. Real version: Cosmos DB point read (section 8)."""
    # .get() gives None when the SKU is not there. PRODUCTS[sku] would crash instead.
    return PRODUCTS.get(sku)


def add_lead(name, interest):
    """Save a sales lead. Real version: a Service Bus queue and a Function (sections 11, 13)."""
    # append() adds one new lead to the end of the list.
    LEADS.append({"name": name, "interest": interest})
    return "Lead saved."


def create_complaint_ticket(order_id, problem):
    """Open a support ticket. Returns its id: T-1001, T-1002, ... Real version: sections 11 to 13."""
    # len(TICKETS) = how many tickets we have. With 0 tickets: 1000 + 0 + 1 = 1001 -> "T-1001"
    # f"..." is a text where Python fills in the part inside { }.
    ticket_id = f"T-{1000 + len(TICKETS) + 1}"
    # Save the ticket, then give its id back to the agent.
    TICKETS.append({"id": ticket_id, "order_id": order_id, "problem": problem})
    return ticket_id


# The loop finds a tool ONLY through this dictionary: the name the model says → the function to run.
TOOLS = {
    "search_knowledge_base": search_knowledge_base,
    "search_catalogue": search_catalogue,
    "lookup_item": lookup_item,
    "add_lead": add_lead,
    "create_complaint_ticket": create_complaint_ticket,
}
