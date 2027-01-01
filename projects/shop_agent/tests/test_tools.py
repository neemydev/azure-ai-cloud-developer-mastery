import pytest

from shop_agent.tools import (
    LEADS,
    TICKETS,
    add_lead,
    create_complaint_ticket,
    lookup_item,
    search_catalogue,
    search_knowledge_base,
)


def test_lookup_item_finds_a_product_by_sku():
    # lookup_item gives a dictionary. ["name"] takes the name out of it.
    assert lookup_item("JKT-204")["name"] == "Summit Jacket"
    assert lookup_item("XXX-000") is None  # unknown SKU: None, not a crash


# The three questions from lesson 4. They share no keyword with the FAQ line that answers them,
# so the old keyword search found nothing for all three.
# parametrize: run the same test once per row. Each row fills in question and best_line.
@pytest.mark.parametrize("question, best_line", [
    ("Can I send my boots back?", "Returns are accepted within 60 days of delivery."),
    ("How much does delivery cost?", "Shipping is free on orders over $100."),
    ("My zip broke. Will you fix it?", "We repair broken zips for free during the warranty."),
])
def test_search_knowledge_base_finds_the_line_by_meaning(question, best_line):
    found = search_knowledge_base(question)

    assert found[0] == best_line  # [0] is the first item, so the best match
    assert len(found) == 2        # len() counts the items: top 2


def test_search_catalogue_finds_products_by_a_word_in_the_name():
    found = search_catalogue("warm jacket")
    # Take only the name of each product found, then compare the list.
    assert [p["name"] for p in found] == ["Summit Jacket"]


def test_add_lead_saves_the_lead():
    assert add_lead("Ana", "tents") == "Lead saved."
    # The list now holds exactly this one lead.
    assert LEADS == [{"name": "Ana", "interest": "tents"}]


def test_ticket_ids_count_up():
    # The first ticket gets 1001, the second gets 1002.
    assert create_complaint_ticket("O-77", "broken zip") == "T-1001"
    assert create_complaint_ticket("O-78", "wrong size") == "T-1002"
    assert len(TICKETS) == 2
