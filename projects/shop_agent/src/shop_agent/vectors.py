"""Vector search by hand (lesson 4). In section 6, pgvector does this work inside PostgreSQL."""

import math  # Python's built-in math tools. We need the square root.


def dot(a, b):
    """Multiply the two lists number by number, then add it all up."""
    # Example: a = [3, 4], b = [4, 3]
    # zip(a, b)       pairs up the numbers by position: (3, 4), (4, 3)
    # for x, y in ... takes one pair at a time: first x=3, y=4, then x=4, y=3
    # x * y           multiplies each pair: 12, 12
    # sum(...)        adds the results: 12 + 12 = 24
    return sum(x * y for x, y in zip(a, b))


def length(a):
    """How long the arrow is."""
    # Example: a = [3, 4]
    # dot(a, a)      the list times itself: 3*3 + 4*4 = 25
    # math.sqrt(25)  the square root: 5.0
    return math.sqrt(dot(a, a))


def cosine_similarity(a, b):
    """How much two arrows point the same way: 1.0 = same direction, 0.0 = unrelated."""
    # Example: a = [3, 4], b = [4, 3]
    # 24 / (5.0 * 5.0) = 0.96, so they point almost the same way.
    # Dividing by the lengths means only the direction counts, not how long the arrows are.
    return dot(a, b) / (length(a) * length(b))


def vector_search(query_vector, items, top_k=2):
    """Score EVERY (text, vector) pair, and return the best top_k as (score, text), best first."""
    # Go through items one by one. Each item is a pair: (text, vector).
    # For each one, build a new pair: (score, text). The [ ] collects them all in a list.
    scored = [(cosine_similarity(query_vector, vector), text) for text, vector in items]

    # Sort by score, because the score comes first in each pair. reverse=True = biggest first.
    scored.sort(reverse=True)

    # [:top_k] keeps only the first top_k items. With top_k=2: the best two.
    return scored[:top_k]
