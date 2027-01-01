import pytest

from shop_agent.fake_embeddings import fake_embed
from shop_agent.vectors import cosine_similarity, vector_search


# The three pairs from lesson 4 that you can check on paper.
# approx: computers store 0.96 as 0.9600000001 or similar, so we never compare with a plain ==.
# parametrize: run the same test once per row. Each row fills in a, b and expected.
@pytest.mark.parametrize("a, b, expected", [
    ([3, 4], [4, 3], 0.96),   # almost the same direction
    ([3, 4], [-4, 3], 0.0),   # at right angles: unrelated
    ([3, 4], [6, 8], 1.0),    # same direction, just longer
])
def test_cosine_similarity(a, b, expected):
    # assert: the test fails if this is not true.
    assert cosine_similarity(a, b) == pytest.approx(expected)


def test_vector_search_returns_the_best_first_and_only_top_k():
    # Three (text, vector) pairs. We search with [1, 0], so "same" must win and "far" must lose.
    items = [("far", [0, 1]), ("same", [1, 0]), ("near", [1, 1])]

    found = vector_search([1, 0], items, top_k=2)

    # Keep only the texts and check their order. "far" is gone, because top_k is 2.
    assert [text for score, text in found] == ["same", "near"]
    # found[0] is the first result, and found[0][0] is its score. The first score must be the bigger one.
    assert found[0][0] > found[1][0]


def test_fake_embed_does_not_know_other_texts():
    # pytest.raises: the test passes only if the code inside gives this error, with this text in it.
    with pytest.raises(KeyError, match="Do you sell kayaks"):
        fake_embed("Do you sell kayaks?")
