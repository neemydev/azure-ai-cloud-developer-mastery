"""The agent's five tools. Today they are all FAKES: the data lives in Python.

Each later section swaps the inside of ONE function for a real Azure service.
The name, the inputs and the kind of result never change, so agent.py never changes.
"""

# Our pretend database. Each FAQ line has a keyword. Searching by MEANING comes in sections 4 to 6.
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
LEADS = []    # becomes a Service Bus queue in section 11
TICKETS = []  # becomes a Service Bus topic in section 11


def search_knowledge_base(query):
    """FAQ lines whose keyword is in the question. Real version: PostgreSQL + pgvector (section 6)."""
    return [text for keyword, text in FAQ if keyword in query.lower()]


def search_catalogue(query):
    """Products whose name contains any word of the query. Real version: Cosmos DB vector search (section 9)."""
    words = query.lower().split()
    return [p for p in PRODUCTS.values() if any(w in p["name"].lower() for w in words)]


def lookup_item(sku):
    """One product by its SKU, or None. Real version: Cosmos DB point read (section 8)."""
    return PRODUCTS.get(sku)


def add_lead(name, interest):
    """Save a sales lead. Real version: a Service Bus queue and a Function (sections 11, 13)."""
    LEADS.append({"name": name, "interest": interest})
    return "Lead saved."


def create_complaint_ticket(order_id, problem):
    """Open a support ticket. Returns its id: T-1001, T-1002, ... Real version: sections 11 to 13."""
    ticket_id = f"T-{1000 + len(TICKETS) + 1}"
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
