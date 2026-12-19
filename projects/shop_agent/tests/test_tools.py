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
    assert lookup_item("JKT-204")["name"] == "Summit Jacket"
    assert lookup_item("XXX-000") is None  # unknown SKU: None, not a crash


def test_search_knowledge_base_finds_the_matching_faq_line():
    assert search_knowledge_base("what is your return policy?") == [
        "Returns are accepted within 60 days of delivery."
    ]
    assert search_knowledge_base("hello") == []  # no keyword: nothing found


def test_search_catalogue_finds_products_by_a_word_in_the_name():
    found = search_catalogue("warm jacket")
    assert [p["name"] for p in found] == ["Summit Jacket"]


def test_add_lead_saves_the_lead():
    assert add_lead("Ana", "tents") == "Lead saved."
    assert LEADS == [{"name": "Ana", "interest": "tents"}]


def test_ticket_ids_count_up():
    assert create_complaint_ticket("O-77", "broken zip") == "T-1001"
    assert create_complaint_ticket("O-78", "wrong size") == "T-1002"
    assert len(TICKETS) == 2
