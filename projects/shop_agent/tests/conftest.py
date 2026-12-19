import pytest

from shop_agent.tools import LEADS, TICKETS


# autouse=True: pytest runs this before EVERY test, without the test asking for it.
# The fake tools keep leads and tickets in two global lists. Emptying them first means
# each test starts clean, so one test can never change another test's result.
@pytest.fixture(autouse=True)
def empty_lists():
    LEADS.clear()
    TICKETS.clear()
